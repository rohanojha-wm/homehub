"""Create initial admin user."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.models import FamilyMember, User, UserRole

Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Check if already seeded
existing = db.query(User).first()
if existing:
    print("Database already seeded. Exiting.")
    sys.exit(0)

# Create admin family member
admin_member = FamilyMember(display_name="Admin", avatar_color="#6366f1")
db.add(admin_member)
db.commit()
db.refresh(admin_member)

# Create admin user
admin_user = User(
    family_member_id=admin_member.id,
    username="admin",
    password_hash=get_password_hash("homehub123"),
    role=UserRole.ADMIN,
)
db.add(admin_user)
db.commit()

print(f"Seeded database with:")
print(f"  Family member: {admin_member.display_name}")
print(f"  User: admin (admin role)")
print(f"  Password: homehub123")
print()
print("⚠️  IMPORTANT: Change the default password after first login!")
print("   You can create additional family members and users from the Settings page.")

db.close()
