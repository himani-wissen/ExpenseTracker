# Improvement Plan — Implemented

## 1. Critical fixes
- [x] Fix main.py NameError + duplicate router registration
- [x] Fix category.py broken property indentation (removed stray module-level property)
- [x] core/dependencies.py: handle ValueError -> 401, check is_active
- [x] auth_service.py: check is_active, normalize email (lowercase)
- [x] auth router: OAuth2PasswordRequestForm login (Swagger-compatible)
- [x] transaction model: Decimal for amount
- [x] category delete: handle FK IntegrityError -> 409 (CategoryInUseException)

## 2. Error handling
- [x] Add exceptions base (AppException) + global exception handlers
- [x] Wire structlog logging middleware + request id
- [x] Consistent exception-driven responses (removed try/except boilerplate)

## 3. Polish
- [x] Remove duplicate get_db (app/dependencies.py now re-exports from app.db.dependencies)
- [x] Remove duplicate get_by_uuid in category_repository
- [x] UserResponse.uuid -> UUID type
- [x] Clean model imports
- [x] Add unique constraints (users.email, categories (user_id,name,type))
- [x] Pin bcrypt==4.0.1 in requirements

## 4. Large-scale
- [x] Pagination for transactions (limit/offset + TransactionListResponse)
- [x] Indexes on FKs/date + migration
- [x] Connection pool tuning (config-driven)
- [x] Dockerfile: remove --reload, non-root user
- [x] Health split live/ready
- [x] Settings: SECRET_KEY min length, CORS, pool
- [x] CORS middleware
- [x] JWT leeway/issuer/audience
- [x] .env.example, .dockerignore
- [x] README updated
</content>
