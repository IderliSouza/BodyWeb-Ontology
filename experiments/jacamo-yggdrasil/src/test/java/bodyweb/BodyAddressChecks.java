package bodyweb;

public final class BodyAddressChecks {
    public static void main(String[] args) {
        var a = new BodyAddress("https://factory.example/workspaces/assembly/", "robot-17");
        require(a.bodyUri().equals("https://factory.example/workspaces/assembly/artifacts/robot-17"));
        var b = new BodyAddress("http://server.example:8089/workspaces/quality", "inspection");
        require(b.collectionUri().equals("http://server.example:8089/workspaces/quality/artifacts/"));
        require(b.bodyUri().endsWith("/inspection"));
        reject("file:///tmp/workspace", "agent");
        reject("https://factory.example/workspaces/a", "../agent");
        reject("https://factory.example/workspaces/a#workspace", "agent");
        System.out.println("PASS: body addresses accept independent hosts, workspaces and resource names.");
    }
    static void require(boolean ok) {
        if (!ok) throw new AssertionError("Generic body address check failed");
    }
    private static void reject(String workspace, String slug) {
        try {
            new BodyAddress(workspace, slug);
        } catch (IllegalArgumentException expected) {
            return;
        }
        throw new AssertionError("Accepted invalid address: " + workspace + " " + slug);
    }
}
