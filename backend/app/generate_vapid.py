"""Generate VAPID keys for Web Push notifications."""
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
import base64


def generate_vapid_keys():
    """Generate VAPID key pair for push notifications."""
    # Generate EC key pair using SECP256R1 curve
    private_key = ec.generate_private_key(ec.SECP256R1())
    
    # Get public key
    public_key = private_key.public_key()
    
    # Serialize private key to PEM
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    # Serialize public key to PEM
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    
    # Convert to base64url format (without padding)
    private_key_b64 = base64.urlsafe_b64encode(private_pem).decode().rstrip('=')
    public_key_b64 = base64.urlsafe_b64encode(public_pem).decode().rstrip('=')
    
    return {
        'private_key': private_key_b64,
        'public_key': public_key_b64,
        'private_pem': private_pem,
        'public_pem': public_pem,
    }


if __name__ == '__main__':
    print("Generating VAPID keys for HomeHub...")
    print("=" * 60)
    
    keys = generate_vapid_keys()
    
    print("\nAdd these to your backend/.env file:\n")
    print(f"VAPID_PUBLIC_KEY={keys['public_key']}")
    print(f"VAPID_PRIVATE_KEY={keys['private_key']}")
    print("\n" + "=" * 60)
    print("\nKeep the private key secret! Never commit it to version control.")
    print("The public key is safe to share with clients.")
