# Security

> [!NOTE]
> How SSL/TLS certificates create trust and encryption: symmetric vs asymmetric keys, certificate authorities, PKI, and the HTTPS handshake.

## SSL and TLS Basics

### Why certificates
- A certificate establishes trust between two parties, e.g. a browser and a web server.
- It lets the client confirm the server is who it claims to be, and enables encryption so credentials or payment data are not sent in plain text.

### Symmetric vs asymmetric encryption

|  | **Symmetric** | **Asymmetric (public-key)** |
| --- | --- | --- |
| Keys | One shared key encrypts and decrypts | Key pair: private key (secret) + public key (shared) |
| Speed | Fast, used for bulk data | Slower |
| Weakness | The key must be shared securely | Key must be bound to an identity (certificates) |

Analogy: the public key is a padlock anyone can use to lock a message; only the private key opens it.

What each key does:
- **Encrypt with the public key** → only the private-key holder can decrypt (confidentiality).
- **Sign with the private key** → anyone with the public key can verify authenticity (digital signature).

### SSH keys: an asymmetric example

``` bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519       # preferred for new keys
ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa       # older RSA alternative

# On the server: authorise the public key
cat id_ed25519.pub >> ~/.ssh/authorized_keys

ssh -i ~/.ssh/id_ed25519 user1@server1
```
- `id_ed25519` / `id_rsa`: private key, never leaves your machine.
- `*.pub`: public key, copied to every server you need to log in to.

### How HTTPS combines both

TLS uses asymmetric cryptography to agree on a symmetric session key, then symmetric encryption for the rest of the session.

Classic RSA key exchange (illustrative):
1. Browser connects to `https://my-bank.com`.
1. Server sends its certificate (public key + identity).
1. Browser verifies the certificate.
1. Browser encrypts a random symmetric session key with the server's public key and sends it.
1. Server decrypts it with its private key.
1. Both sides use the symmetric key for the session.

> [!NOTE]
> Modern TLS normally uses ephemeral Diffie-Hellman (ECDHE) for forward secrecy: the certificate only authenticates the server, and the session key is agreed by key exchange instead of being encrypted with the server's public key.

### Handshake summary
1. Client connects to `https://example.com`.
1. Server sends its certificate.
1. Client verifies it (name match, CA signature, validity).
1. Both agree on a symmetric session key (usually ECDHE).
1. Application data flows with symmetric encryption.

The CA root public key in the client's trust store is what validates the server certificate's signature.

**Client certificates**: the server can also request and validate a certificate from the client (mutual TLS). Common in enterprise or high-security setups, rare on public websites.

### Why encryption alone is not enough

An attacker can host a copy of your bank's site with their own certificate. The connection is encrypted, but to the attacker, so they still receive your credentials. Trust comes from validating **who** the certificate belongs to, not just from encryption.

### How browsers validate certificates

A certificate holds identity data (subject/CN and Subject Alternative Names), the public key, and a CA signature. The browser checks:
- The subject or a SAN matches the URL's hostname.
- The signature verifies with the issuing CA's public key, chaining up to a trusted root.
- The certificate is within its validity dates and, where applicable, not revoked (CRL/OCSP).

Self-signed certificates or unknown CAs trigger a browser warning.

### Certificate authorities and CSRs
- A CA (e.g. DigiCert, GlobalSign, Let's Encrypt) validates domain ownership, and for higher levels the organisation, then signs your certificate.
- Browsers and OSes ship the CA root certificates, so certificates they sign are trusted automatically.

Create a private key and a Certificate Signing Request:

``` bash
openssl genrsa -out my-bank.key 2048
openssl req -new -key my-bank.key -out my-bank.csr \
  -subj "/C=US/ST=CA/O=MyOrg/CN=my-bank.com"
```

Send `my-bank.csr` to the CA; it returns the signed certificate (`my-bank.crt`).

**Private CA**: for internal services, run your own CA and install its root certificate on company devices so internally signed certificates are trusted.

### Public Key Infrastructure (PKI)

PKI is the whole system of technology, processes, and people that issues, distributes, validates, and revokes keys and certificates.

### File naming conventions

| **Type** | **Typical extensions** | **Examples** |
| --- | --- | --- |
| Certificate / public key | `.crt`, `.pem` | `server.crt`, `server.pem`, `client.crt` |
| Private key | `.key`, `-key.pem` | `server.key`, `server-key.pem`, `client.key` |

Rule of thumb: if the name contains `key`, it is usually the private key.

> [!NOTE]
> Never expose a private key. A leaked key lets attackers impersonate the server or decrypt traffic. Restrict file permissions (`chmod 600`), use encrypted storage or an HSM, and never commit keys to Git.

### Inspect a server certificate

``` bash
openssl s_client -connect example.com:443 -servername example.com
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

Common TLS failures:
- expired certificate
- hostname mismatch (name not in CN/SAN)
- incomplete certificate chain (intermediate missing)
- unsupported protocol version or cipher
- wrong system time on the client or server

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Security/SSL-and-TLS-Basics](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/Security/SSL-and-TLS-Basics)
- OpenSSL: [https://www.openssl.org](https://www.openssl.org)
- IETF TLS working group: [https://datatracker.ietf.org/wg/tls/about/](https://datatracker.ietf.org/wg/tls/about/)
