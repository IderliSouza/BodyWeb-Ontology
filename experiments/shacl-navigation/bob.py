#!/usr/bin/env python3
"""Bob enters DockA with a goal: box01 should be at ZoneB.

Run against the existing local RDF server:
  python experiments/shacl-navigation/bob.py

Or run self-contained (starts/stops the same server):
  python experiments/shacl-navigation/bob.py --demo
  python experiments/shacl-navigation/bob.py --demo --overweight

This is a simple proof of concept, NOT generic automatic planning.
"""
from __future__ import annotations

import argparse
from http.server import ThreadingHTTPServer
from threading import Thread

from rdflib import Graph, RDF, SH, URIRef

from demo import (BW, DEMO, EX, HMAS, TD, build_assessment, check,
                  crawl, handler_for, world)


def local_name(uri):
    return str(uri).rstrip("/").rsplit("/", 1)[-1]


def postcondition_supports_goal(shapes, post):
    """Recognize this demo's known destination pattern, not arbitrary SHACL."""
    for prop in shapes.objects(post, SH.property):
        if (prop, SH.path, DEMO.currentWorkspace) in shapes and (
            prop, SH.equals, DEMO.destination
        ) in shapes:
            return True
    return False


def bob():
    cargo = EX.box01
    destination = EX.ZoneB   # Bob's INTERNAL goal, not a property of Charlie.
    print(f"BOB: quero que {local_name(cargo)} esteja em {local_name(destination)}.")
    print("BOB: entrei na DockA; recuperando RDF pela rede...")

    graph, visited = crawl(EX.DockA)
    bodies = [resource for resource in graph.objects(EX.DockA, HMAS.contains)
              if (resource, RDF.type, BW.Body) in graph]
    print(f"BOB: encontrei {len(bodies)} corpo(s) na DockA.")

    candidates = []
    for body in bodies:
        print(f"\nCorpo observado: {local_name(body)}")
        for signifier in graph.objects(body, HMAS.exposesSignifier):
            context = graph.value(signifier, BW.recommendsContext)
            context_ok = context is not None and check(graph, graph, context, cargo)[0]
            print(f"  Signifier {local_name(signifier)}: contexto relevante = {context_ok}")

            for affordance in graph.objects(signifier, BW.signifies):
                if (affordance, RDF.type, TD.InteractionAffordance) in graph or (
                    affordance, RDF.type, TD.ActionAffordance
                ) in graph:
                    print(f"  {local_name(affordance)}: interação TD (não é transporte).")
                    continue
                if (affordance, RDF.type, BW.ObservableAffordance) not in graph:
                    continue

                posts = list(graph.objects(affordance, BW.hasPostcondition))
                goal_compatible = any(postcondition_supports_goal(graph, post)
                                      for post in posts)
                print(f"  ObservableAffordance {local_name(affordance)}")
                print(f"    Pós-condição compatível com objetivo de destino: {goal_compatible}")
                if not goal_compatible:
                    continue

                try:
                    assessment = build_assessment(graph, body, cargo, destination)
                except ValueError as exc:
                    print(f"    Não foi possível avaliar: {exc}")
                    continue

                pres = list(graph.objects(affordance, BW.hasPrecondition))
                pre_results = [(local_name(shape),
                                check(graph, graph, shape, assessment)[0])
                               for shape in pres]
                for name, conforms in pre_results:
                    print(f"    Pré-condição {name}: {'conforme' if conforms else 'não conforme'}")

                # This evaluates the CURRENT state, not the claimed future effect.
                current = check(graph, graph, EX.GoodsAtDestination, assessment)[0]
                print(f"    Objetivo já satisfeito no ambiente atual: {current}")

                if context_ok and pre_results and all(x[1] for x in pre_results):
                    candidates.append((body, affordance))

    print("\nCONCLUSÃO:")
    if candidates:
        for body, affordance in candidates:
            print(f"  {local_name(body)} é candidato para {local_name(affordance)}.")
        print("  Apenas a capacidade publicada foi validada nesta demonstração.")
        print("  A pós-condição sugere compatibilidade com o objetivo, mas")
        print("  NÃO comprova execução, disponibilidade, aceitação ou sucesso.")
    else:
        print("  Nenhum candidato teve contexto, pós-condição e pré-condições")
        print("  demonstrados como compatíveis pelos dados disponíveis.")
    return bool(candidates)


def main():
    parser = argparse.ArgumentParser(description="Bob's RDF/SHACL warehouse demo")
    parser.add_argument("--demo", action="store_true",
                        help="Start a temporary local RDF HTTP server automatically")
    parser.add_argument("--overweight", action="store_true",
                        help="Only with --demo: change cargo mass to 25 kg")
    args = parser.parse_args()
    if args.overweight and not args.demo:
        parser.error("--overweight requires --demo")
    if args.demo:
        server = ThreadingHTTPServer(("127.0.0.1", 8765),
                                     handler_for(world(overweight=args.overweight)))
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            candidate_found = bob()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)
    else:
        candidate_found = bob()
    if candidate_found == args.overweight:
        raise SystemExit("Unexpected candidate decision for test scenario")


if __name__ == "__main__":
    main()
