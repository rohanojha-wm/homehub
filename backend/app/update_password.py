"""Update admin user password."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.models import User, FamilyMember

db = SessionLocal()

# Find or create admin user
admin_user = db.query(User).filter(User.username == "admin").first()

if not admin_user:
    print("Admin user not found. Creating new admin user...")
    
    # Create admin family member if it doesn't exist
    admin_member = db.query(FamilyMember).filter(FamilyMember.display_name == "Admin").first()
    if not admin_member:
        admin_member = FamilyMember(display_name="Admin", avatar_color="#6366f1")
        db.add(admin_member)
        db.commit()
        db.refresh(admin_member)
    
    # Create admin user
    admin_user = User(
        family_member_id=admin_member.id,
        username="admin",
        password_hash=get_password_hash("homehub123"),
        role="admin",
        is_active=True,
    )
    db.add(admin_user)
    db.commit()
    print(f"✓ Created admin user with password: homehub123")
else:
    # Update password
    new_password = input("Enter new password for admin user: ")
    if not new_password:
        print("No password entered. Exiting.")
        sys.exit(0)
    
    admin_user.password_hash = get_password_hash(new_password)
    db.commit()
    print(f"✓ Updated password for admin user")

print(f"\nYou can now login with:")
print(f"  Username: admin")
print(f"  Password: {'homehub123' if not admin_user else '[your new password]'}")

db.close()