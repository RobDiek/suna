# 🚀 Quick Start: Dev Sign-In

Skip email verification and sign in instantly for development.

## Fastest Way to Sign In

```bash
cd /root/suna/apps/frontend
./dev-signin.sh test@example.com
```

That's it! ✨

## What It Does

1. Creates a new test user or signs in existing one
2. Auto-confirms email (no verification link needed)
3. Returns user ID and dashboard link
4. Ready to test immediately

## Examples

### Sign in with custom email
```bash
./dev-signin.sh yourname@example.com
```

### Sign in with different base URL
```bash
./dev-signin.sh test@example.com http://localhost:3001
```

### Create multiple test users
```bash
./dev-signin.sh user1@test.com
./dev-signin.sh user2@test.com
./dev-signin.sh user3@test.com
```

### Using curl directly
```bash
curl -X POST http://localhost:3000/auth/dev-signin \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com"}'
```

## Expected Response

```
🔐 Dev Sign-In Helper
📧 Email: test@example.com
🌐 Base URL: http://localhost:3000
⏳ Signing in...
✅ Success!
👤 User ID: 550e8400-e29b-41d4-a716-446655440000
📍 Redirect to: http://localhost:3000/dashboard

Visit: http://localhost:3000/dashboard
```

## Requirements

- ✅ App running in development mode (`NODE_ENV=development`)
- ✅ Supabase credentials configured
- ✅ Valid email format

## Troubleshooting

**"Dev signin is only available in development"**
```bash
NODE_ENV=development npm run dev
```

**Script not working?**
```bash
chmod +x dev-signin.sh
./dev-signin.sh test@example.com
```

## Full Documentation

See `DEV_SIGNIN.md` for detailed information about:
- How it works
- All usage methods
- Security considerations
- Testing scenarios
- Cleanup before production

## Quick Cleanup

Before deploying to production:
```bash
rm -rf src/app/auth/dev-signin/
rm dev-signin.sh
# Manually remove devSignIn function from src/app/auth/actions.ts
```

---

Happy testing! 🎉
