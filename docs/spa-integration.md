# SPA Integration & Firestore Security Guide

This guide details the handoff between the `match-the-reel-mcp` server and the React SPA. It covers OAuth 2.1 implementation, token management, and the required Firestore Security Rules to protect user-scoped movie data.

## 1. Firestore Security Rules

To ensure that users can only access their own movie data, you must apply the following security rules to your Firebase project. These rules enforce that all operations on the `movies` collection are scoped to the authenticated user's `uid`.

```javascript
service cloud.firestore {
  match /databases/{database}/documents {
    // Helper to check if the user is authenticated
    function isAuthenticated() {
      return request.auth != null;
    }

    // Helper to check if the user owns the document
    function isOwner(userId) {
      return request.auth.uid == userId;
    }

    // Match movie documents scoped by userId
    match /users/{userId}/movies/{movieId} {
      allow read, write: if isAuthenticated() && isOwner(userId);
    }

    // Match OAuth-related collections (Server-side only, typically)
    // If the SPA needs to read client info, add specific rules here.
    match /oauth_clients/{clientId} {
      allow read: if true; // Publicly readable for identification
      allow write: if false; // Only manageable via admin/DCR
    }
  }
}
```

## 2. OAuth 2.1 Authorisation Flow

The `match-the-reel-mcp` server implements OAuth 2.1 with Proof Key for Code Exchange (PKCE). The SPA should follow these steps:

1.  **Dynamic Client Registration (Optional/Once)**: Register the SPA if it doesn't have a `client_id`.
2.  **Authorisation Request**: Redirect the user to `/auth/authorize` with PKCE parameters.
3.  **Consent**: The user approves access on the MCP server's consent screen.
4.  **Authorisation Response**: The server redirects back to the SPA with an `authorization_code`.
5.  **Token Request**: The SPA exchanges the `code` and `code_verifier` for an `access_token` and `refresh_token`.

### PKCE Parameters
-   `code_challenge`: `BASE64URL-ENCODE(SHA256(ASCII(code_verifier)))`
-   `code_challenge_method`: `S256`

## 3. Sample React Hook: `useOAuth`

Below is a sample implementation of a React hook to handle the OAuth flow and PKCE generation.

```typescript
import { useState, useCallback } from 'react';

const MCP_BASE_URL = 'https://your-mcp-server.com';
const REDIRECT_URI = window.location.origin + '/callback';
const CLIENT_ID = 'your-client-id';

export function useOAuth() {
  const [accessToken, setAccessToken] = useState<string | null>(null);

  // Helper to generate PKCE Verifier and Challenge
  const generatePKCE = async () => {
    const verifier = Array.from(crypto.getRandomValues(new Uint8Array(32)))
      .map(b => b.toString(16).padStart(2, '0'))
      .join('');
    
    const encoder = new TextEncoder();
    const data = encoder.encode(verifier);
    const hash = await crypto.subtle.digest('SHA-256', data);
    const challenge = btoa(String.fromCharCode(...new Uint8Array(hash)))
      .replace(/\+/g, '-')
      .replace(/\//g, '_')
      .replace(/=+$/, '');

    return { verifier, challenge };
  };

  const login = useCallback(async () => {
    const { verifier, challenge } = await generatePKCE();
    
    // Store verifier in sessionStorage for the callback phase
    sessionStorage.setItem('pkce_verifier', verifier);
    
    const params = new URLSearchParams({
      response_type: 'code',
      client_id: CLIENT_ID,
      redirect_uri: REDIRECT_URI,
      scope: 'movies:read movies:write',
      code_challenge: challenge,
      code_challenge_method: 'S256',
      state: crypto.randomUUID(),
    });

    window.location.href = `${MCP_BASE_URL}/auth/authorize?${params.toString()}`;
  }, []);

  const handleCallback = useCallback(async (code: string) => {
    const verifier = sessionStorage.getItem('pkce_verifier');
    if (!verifier) throw new Error('Missing PKCE verifier');

    const response = await fetch(`${MCP_BASE_URL}/auth/token`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({
        grant_type: 'authorization_code',
        client_id: CLIENT_ID,
        client_secret: '...', // Public clients may omit or use DCR secret
        code,
        code_verifier: verifier,
        redirect_uri: REDIRECT_URI,
      }),
    });

    const data = await response.json();
    setAccessToken(data.access_token);
    // Store data.refresh_token securely
  }, []);

  return { login, handleCallback, accessToken };
}
```

## 4. MCP Handoff

Once the SPA has an `access_token`, it can initialise the MCP client to communicate with the server's tools.

```typescript
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { SSEClientTransport } from "@modelcontextprotocol/sdk/client/sse.js";

const transport = new SSEClientTransport(
  new URL(`${MCP_BASE_URL}/mcp`),
  {
    headers: {
      Authorization: `Bearer ${accessToken}`
    }
  }
);

const client = new Client(
  { name: "match-the-reel-spa", version: "1.0.0" },
  { capabilities: { tools: {} } }
);

await client.connect(transport);
```

## 5. Security Recommendations

-   **State Parameter**: Always use a unique `state` parameter to prevent CSRF attacks.
-   **Secure Storage**: Store tokens in a secure manner (e.g., `HttpOnly` cookies if possible, or encrypted in-memory state). Avoid `localStorage` for sensitive tokens.
-   **Token Rotation**: Use the `refresh_token` to obtain new `access_token`s without re-prompting the user.
