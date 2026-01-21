# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a recycle collection system with three main components:
1. **FastAPI backend** (`api.py`) - REST API for IoT device integration
2. **Streamlit frontend** (`ui.py`) - Web dashboard for users and administrators
3. **File-based database** (`db.py`) - JSON-based data persistence layer

The system manages users, NFC cards, recycling points, and collection box status.

## Running the Application

### Start Both Services
```bash
bash run.sh
```
This launches both the API server (port 8000) and Streamlit frontend (default port 8501) in the background.

### Start Services Individually
```bash
# API server only
python api.py

# Streamlit frontend only
streamlit run ui.py
```

### Stop Services
Press `Ctrl+C` when using `run.sh`, or manually kill the processes.

## Architecture

### Three-Tier Design
- **Presentation Layer**: Streamlit UI with role-based access (user/admin dashboards)
- **API Layer**: FastAPI endpoints designed for IoT device integration (all GET methods for device compatibility)
- **Data Layer**: JSON files in `data/` directory

### Data Files (data/)
- `users.json`: Array of user objects with fields:
  - `Id` (string|null): NFC card ID
  - `username` (string): User identifier
  - `passward` (string): Password (note: intentional spelling)
  - `user_type` (string): "user" or "admin"
  - `IsMember` (boolean|null): Member status
  - `IsRecycling` (boolean|null): Currently using recycling box
  - `Points` (number|null): User points

- `boxes.json`: Array of collection box objects with fields:
  - `box_id` (string): Box identifier
  - `location` (string): Physical location
  - `status` (string): "稼働中", "満杯", "メンテナンス中", or "停止中"
  - `fill_level` (number): Fill percentage (0-100)

- `history.json`: Array of history objects with fields:
  - `timestamp` (string): ISO format timestamp
  - `username` (string): User who performed action
  - `action` (string): Action description

**Important**: All data files are **JSON arrays**. The `load_*()` and `save_*()` functions in `db.py` use `json.load()` and `json.dump()` with `ensure_ascii=False` to preserve Japanese characters.

### API Endpoints (api.py)

All API endpoints use GET methods for IoT device compatibility:

- `GET /api/get_user?nfc_id=046579A6722681` - Get user info by NFC ID
  - Returns: username, user_type, IsMember, IsRecycling, Points
- `GET /api/add_points?username=user1&points=10` - Update user points (overwrites existing)
- `GET /api/get_box?box_id=BOX-001` - Get collection box status
- `GET /api/update_box?box_id=BOX-001&fill_level=80&status=満杯` - Update box status (partial updates supported)

### Streamlit UI (ui.py)

**State Management**:
- Uses `st.session_state` for current session
- Uses `extra_streamlit_components.CookieManager` for persistent login
- Auto-refresh configurable via sidebar toggle

**Two Dashboard Types**:
1. **User Dashboard** (`user_dashboard()`): Points display, NFC card linking, recycling status, auto-refresh enabled by default (2s)
2. **Admin Dashboard** (`admin_dashboard()`): User management, box status management with `st.data_editor`, auto-refresh disabled by default (5s) to prevent disruption during editing

**Authentication Flow**:
- Login sets both session state and cookies
- Auto-login from cookies on page load
- Logout clears cookies and sets `logout_clicked` flag to prevent immediate auto-login

### Database Module (db.py)

**Key Functions**:
- `init_db()`: Creates `data/` directory and initializes JSON files with default data if missing
- `load_users()`, `save_users(users_list)`: User data operations (returns/accepts list of dicts)
- `load_boxes()`, `save_boxes(boxes_list)`: Collection box data operations (returns/accepts list of dicts)

**Data Persistence Pattern**:
1. Load data into list of dictionaries: `users = load_users()`
2. Modify data using list operations and dictionary access
3. Save data back to JSON (must explicitly call `save_*()`)

**Search Pattern**:
- Use `next((item for item in list if condition), None)` for finding single items
- Use list comprehensions `[item for item in list if condition]` for filtering multiple items

## Development Notes

### Adding New Data Fields
When adding fields to JSON objects:
1. Update the object structure in `init_db()` for initial data
2. Update relevant `st.column_config` in Streamlit UI if using `st.data_editor`
3. Handle null values appropriately (especially for admin users where Points, IsMember, IsRecycling are null)
4. Update API endpoints to return new fields if needed

### API Design Constraint
All endpoints use GET for IoT device compatibility. When adding endpoints that modify data, note the comment in `api.py:29-30` explaining this design decision.

### Auto-Refresh Behavior
- User dashboard: Default ON (2000ms) - for real-time points updates
- Admin dashboard: Default OFF (5000ms) - prevents data loss during editing
- Auto-refresh uses `streamlit_autorefresh` component with `limit=None` for infinite refresh

### Data Validation
Both user and box data undergo validation before saving in the admin dashboard:

**Box Validation** (ui.py:106-116):
- `box_id`, `location`, and `status` are required fields
- `fill_level` is optional (defaults to 0 if NaN/None/empty)
- Empty/whitespace-only values are rejected

**User Validation** (ui.py:118-134):
- `username`, `passward`, and `user_type` are required for all users
- `Id` (NFC ID) is required ONLY for regular users (user_type="user")
- Admin users have their `Id`, `Points`, `IsMember`, `IsRecycling` fields forced to null on save (ui.py:219-224)
- Regular users have default values applied: Points=0, IsMember=True, IsRecycling=False if not set

Validation errors are displayed in the UI and prevent saving until resolved.

### Testing
Run validation tests:
```bash
python test_validation.py
```
This tests the validation logic for both users and boxes, including edge cases for admin vs. regular users.

### Dependencies
Install dependencies from `requirements.txt`:
```bash
pip install -r requirements.txt
```
Includes: FastAPI, uvicorn, Streamlit, extra-streamlit-components, streamlit-autorefresh, requests

### Testing Credentials
Default users created by `init_db()`:
- User: `user1` / `pass1` (NFC: 046579A6722681, 150 points, member, not recycling)
- User: `user2` / `pass2` (no NFC, 50 points, member, not recycling)
- Admin: `admin` / `admin` (NFC: ADMIN-001, but forced to null on first admin dashboard save)
