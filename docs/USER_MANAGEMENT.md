# User Management Guide

## Initial Setup

When you first deploy HomeHub, the seed script creates:

- **1 Admin User:**
  - Username: `admin`
  - Password: `homehub123`
  - Role: Admin
  - Family Member: "Admin"

## After First Login

### Step 1: Change Admin Credentials (Recommended)

1. Log in as `admin`
2. Go to **Settings** → **Family Members**
3. Click **+ Add Member**
4. Add yourself:
   - Display Name: Your name (e.g., "Dad" or "John")
   - Avatar Color: Choose a color
5. Click **Create**

**Note:** Currently, user account creation is done through the database directly. 
Future versions will include a UI for creating user accounts.

### Step 2: Create Additional Family Members

For each family member:

1. Go to **Settings** → **Family Members**
2. Click **+ Add Member**
3. Enter:
   - Display Name (e.g., "Mom", "Sarah", "Mike")
   - Avatar Color
4. Click **Create**

### Step 3: Assign Tasks

1. Go to **Tasks**
2. Create a new task
3. Choose assignment type:
   - **Individual:** Assign to one person
   - **Shared:** Anyone can complete it
4. Select the family member to assign to

## Creating User Accounts

Currently, user accounts are created directly in the database. Here's how:

### Option 1: Using SQLite Directly

```bash
# SSH into your server or use local terminal
cd /path/to/homehub/backend
sqlite3 homehub.db

# Insert a new family member
INSERT INTO family_members (display_name, avatar_color, is_active, created_at) 
VALUES ('Mom', '#ec4899', 1, datetime('now'));

# Get the family_member_id from the result
SELECT * FROM family_members;

# Insert a new user (replace FAMILY_MEMBER_ID with actual ID)
INSERT INTO users (family_member_id, username, password_hash, role, is_active, created_at) 
VALUES (
  FAMILY_MEMBER_ID,
  'mom',
  '$2b$12$...',  -- Use get_password_hash() to generate
  'admin',  -- or 'member'
  1,
  datetime('now')
);
```

### Option 2: Using Python Script

Create a script `create_user.py`:

```python
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.models import FamilyMember, User, UserRole

db = SessionLocal()

# Create family member
member = FamilyMember(display_name="Mom", avatar_color="#ec4899")
db.add(member)
db.commit()

# Create user
user = User(
    family_member_id=member.id,
    username="mom",
    password_hash=get_password_hash("secure_password"),
    role=UserRole.ADMIN  # or UserRole.MEMBER
)
db.add(user)
db.commit()

print(f"Created user: mom (family member: {member.display_name})")
db.close()
```

Run it:
```bash
cd backend
source venv/bin/activate
python create_user.py
```

## User Roles

### Admin
- Can create/edit/delete any task
- Can manage family members
- Can view all task history
- Can configure notification settings for all users

### Member
- Can view and complete assigned tasks
- Can view task history
- Can configure own notification settings
- Cannot create/delete tasks (yet - future feature)

## Best Practices

1. **One admin user** for the household manager
2. **Create family members** for everyone who participates
3. **Assign tasks** to specific people for accountability
4. **Use shared tasks** for tasks anyone can do (e.g., "Take out trash")
5. **Enable notifications** for each user on their devices
6. **Change default passwords** immediately after setup

## Future Enhancements

Planned features for easier user management:

- [ ] UI for creating user accounts
- [ ] Password reset functionality
- [ ] User profile editing
- [ ] Role management UI
- [ ] Invite system for family members
