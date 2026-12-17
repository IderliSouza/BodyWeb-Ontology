package bodyweb;

import java.net.URI;

/** Configured Web identity, independent of any particular agent or scenario. */
record BodyAddress(String workspaceUri, String slug) {
    BodyAddress {
        workspaceUri = normalizeWorkspace(workspaceUri);
        if (slug == null || !slug.matches("[A-Za-z0-9._~-]+") ||
                slug.equals(".") || slug.equals("..")) {
            throw new IllegalArgumentException("Invalid body resource slug: " + slug);
        }
    }

    static String normalizeWorkspace(String value) {
        URI uri = URI.create(value).normalize();
        if (!("http".equalsIgnoreCase(uri.getScheme())
            || "https".equalsIgnoreCase(uri.getScheme()))
                || uri.getHost() == null || uri.getRawQuery() != null
                || uri.getRawFragment() != null || uri.getRawUserInfo() != null) {
            throw new IllegalArgumentException("Expected an absolute HTTP workspace URI: " +
                value);
        }
        return uri.toString().replaceAll("/+$", "");
    }

    String collectionUri() {
        return workspaceUri + "/artifacts/";
    }

    String bodyUri() {
        return collectionUri() + slug;
    }
}
