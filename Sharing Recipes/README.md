# Sharing Recipes 🍳

A Flask + SQLAlchemy REST API for sharing recipes, with role-based upload permissions, automatic image-variant generation, and ingredient-based recipe search with a match score.

## Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Key Features](#key-features)
- [Architecture](#architecture)
- [Data Model](#data-model)
- [Project Structure](#project-structure)
- [Setup & Running](#setup--running)
- [Environment Variables](#environment-variables)
- [API Endpoints](#api-endpoints)

## Overview

Users sign up, log in, and can browse all shared recipes. Uploading a new recipe requires **content-uploader permission**, which is either granted automatically at sign-up (to the configured admin ID) or requested afterward via a dedicated endpoint. When a recipe is added, its image is automatically processed into multiple visual variants (circle crop, rotation, grayscale) and stored alongside the original. Users can also search recipes by the ingredients they have on hand, ranked by how well each recipe matches.

## Tech Stack

- **Python 3 / Flask** – Blueprint-based REST API
- **SQLAlchemy ORM** (`declarative_base`) – data access, with a dedicated repository layer
- **bcrypt** – password hashing
- **Pillow** – server-side image processing (recipe image variants)
- **SQLite** – database
- **flask-cors**, **python-dotenv**

## Key Features

- 🔐 **Authentication** – Sign-up and login with bcrypt-hashed passwords; the configured `ADMIN_ID` is automatically granted the Manager role and uploader permission at registration. The logged-in user's identity is stored in Flask's **signed, HTTP-only session cookie** (not a raw client-editable cookie), so it can't be tampered with client-side.
- 🛡️ **Role-Based Access Control** – `requires_content_role` / `requires_manager_role` decorators guard endpoints based on `UserRole` (Simple / Content / Manager) and an `is_approved_uploader` flag.
- 📩 **Two-Step Uploader Approval** – A regular user requests content-uploader access (`PATCH /api/be_uploader`), which only flags the request; a **Manager** must then approve it (`PATCH /api/give_permission`) before the user can actually upload — a user can never self-approve.
- 👥 **Manager Administration** – Managers can approve pending uploader requests and remove users (`DELETE /api/delete_user`).
- 🍲 **Recipe Management** – Add recipes with a name, type, instructions, and a structured list of ingredients (name, quantity, unit).
- 🖼️ **Automatic Image Processing** – On recipe creation, the uploaded image is automatically converted into three variants (circular crop, rotated, grayscale) in addition to the original, all persisted to the recipe record and served back to the client at `/static/uploads/recipes/...`.
- 🔎 **Ingredient-Based Search with Match Scoring** – Given a list of ingredients the user has, the system returns all recipes with at least a 20% ingredient overlap, ranked by match percentage (`shared ingredients ÷ total recipe ingredients`).

## Architecture

The backend follows a clean **layered architecture**:

- **Routes** (`app/api/`) – Flask Blueprints exposing the REST endpoints, handling HTTP concerns only.
- **Services** (`app/services/`) – Business logic: authentication, recipe creation/search, image processing.
- **Repositories** (`app/repositories/`) – Data-access layer wrapping SQLAlchemy sessions, isolating the services from persistence details.
- **Models** (`app/models/`) – SQLAlchemy ORM entities.

## Data Model

- **User** – `user_id`, `name`, `email`, `role` (`Simple` / `Content` / `Manager`), `is_approved_uploader`, bcrypt-hashed `password`.
- **Recipe** – `recipe_id`, `name`, `type`, `Instructions`, `image_path`, `variation_paths` (JSON), linked to its owning `User_id` and its `Ingredient` list.
- **Ingredient** – `name`, `quantity`, `unit`, linked to a `Recipe`.

## Project Structure

```
Sharing Recipes/
├── app/
│   ├── api/                  # Blueprints: auth_routes, recipe_routes
│   ├── services/              # auth_service, recipe_service, image_service
│   ├── repositories/          # user_repository, recipe_repository
│   ├── models/                # base_model, user, recipe
│   ├── templates/index.html
│   ├── config.py
│   ├── extensions.py           # SQLAlchemy session setup
│   └── __init__.py             # create_app()
├── scripts/init_db.py
├── pictures/                   # Uploaded recipe images + generated variants
├── database.py                 # SQLAlchemy declarative Base
├── create_tables.py             # DB schema initialization script
├── client.py                    # Manual API test client
└── wsgi.py                      # App entry point
```

## Setup & Running

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
git clone <repo-url>
cd "Sharing Recipes"
pip install -r requirements.txt   # Flask, SQLAlchemy, bcrypt, Pillow, flask-cors, python-dotenv
```

Create a `.env` file (see below), then initialize the database:

```bash
python create_tables.py
```

Run the server:

```bash
python wsgi.py
# or: flask --app wsgi run
```

## Environment Variables

Create a `.env` file in the project root:

```
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///data.db
UPLOAD_ROOT=./pictures
ADMIN_ID=123456789
```

> ⚠️ Never commit a real `.env` file — this project's `.env` in development only contains placeholder values, but be sure to add `.env` and `*.db` to `.gitignore` before pushing.

## API Endpoints

### Auth – `/api`
| Method | Path | Description |
|---|---|---|
| POST | `/api/log_in` | Log in with `user_id` + `password` |
| POST | `/api/sign_up` | Register a new user |
| POST | `/api/log_out` | Clear the session |
| PATCH | `/api/be_uploader` | Request content-uploader permission (step 1 of 2) |
| PATCH | `/api/give_permission` | *(Manager only)* Approve a pending uploader request (step 2 of 2) |
| DELETE | `/api/delete_user` | *(Manager only)* Remove a user |

### Recipes – `/api`
| Method | Path | Description |
|---|---|---|
| GET | `/api/recipes` | List all recipes |
| POST | `/api/search` | Search recipes by a list of ingredients, ranked by match score |
| POST | `/api/add_recipe` | Add a new recipe (requires uploader permission) |

---
Built with Flask, SQLAlchemy, and Pillow
