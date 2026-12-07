"""Reset admin user password to homehub123."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.models import User, FamilyMember

db = SessionLocal()

# Find admin user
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
    print("✓ Created admin user with password: homehub123")
else:
    # Reset password
    admin_user.password_hash = get_password_hash("homehub123")
    admin_user.is_active = True
    db.commit()
    print("✓ Reset password for admin user to: homehub123")

print(f"\n✓ Database ready!")
print(f"  Username: admin")
print(f"  Password: homehub123")
print(f"\n⚠️  Remember to change this password after first login!")

db.close()