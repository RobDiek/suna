# Development Sign-In (Skip Email Verification)

This guide explains how to use the development sign-in feature to automatically sign in without requiring email verification.

## Overview

The dev signin feature allows developers to:
- ✅ Sign in without waiting for email verification links
- ✅ Automatically create and confirm user accounts
- ✅ Quickly test the authentication flow in development

⚠️ **This is development-only and will NOT work in production.**

## How It Works

The dev signin implementation consists of:

1. **API Route** (`src/app/auth/dev-signin/route.ts`)
   - Only available in development mode (`NODE_ENV === 'development'`)
   - Creates a new user with an auto-confirmed email
   - Falls back to OTP if user already exists
   - Returns JSON with user ID and redirect URL

2. **Server Action** (`src/app/auth/actions.ts` - `devSignIn` function)
   - Wrapper for the API route
   - Handles form data and redirects

3. **CLI Helper** (`dev-signin.sh`)
   - Bash script for quick command-line sign-in
   - Useful for testing and automation

## Usage Methods

### Method 1: Using the Shell Script (Easiest)

```bash
# From the frontend directory
./dev-signin.sh test@example.com

# With custom base URL
./dev-signin.sh test@example.com http://localhost:3000
```

Expected output:
```
🔐 Dev Sign-In Helper
📧 Email: test@example.com
🌐 Base URL: http://localhost:3000
⏳ Signing in...
✅ Success!
👤 User ID: abc123...
📍 Redirect to: http://localhost:3000/dashboard

Visit: http://localhost:3000/dashboard
```

### Method 2: Using curl

```bash
curl -X POST http://localhost:3000/auth/dev-signin \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "returnUrl": "/dashboard"}'
```

Response:
```json
{
  "success": true,
  "method": "dev_signin",
  "message": "Signed in successfully (dev mode)",
  "userId": "abc123...",
  "email": "test@example.com",
  "redirectTo": "/dashboard"
}
```

### Method 3: Using Form Submission (In UI)

If you want to add a dev sign-in button to your auth page, you can use the `devSignIn` server action:

```tsx
import { devSignIn } from '@/app/auth/actions';

export function DevSignInForm() {
  const [state, formAction] = useFormState(devSignIn, {});
  
  return (
    <form action={formAction}>
      <input type="email" name="email" placeholder="test@example.com" required />
      <input type="hidden" name="origin" value="http://localhost:3000" />
      <button type="submit">Dev Sign In</button>
    </form>
  );
}
```

## Quick Testing Script

Create multiple test users:

```bash
#!/bin/bash
for i in {1..5}; do
  ./dev-signin.sh "user$i@test.com"
  sleep 1
done
```

## Security Considerations

⚠️ **CRITICAL: Production Safety**

The dev signin feature:
- ✅ Checks `NODE_ENV === 'development'` before allowing access
- ✅ Returns 403 Forbidden in production
- ✅ Logs all dev signin attempts to console
- ✅ Marks users with `dev_signin: true` metadata (for identification)

### Before Deploying to Production:
1. Ensure `NODE_ENV` is set to `production`
2. The endpoint will automatically be disabled
3. Consider removing dev-signin.sh from production builds
4. Remove the `devSignIn` function if it's exposed in UI

## Testing Scenarios

### Test 1: New User
```bash
./dev-signin.sh newuser@example.com
# Should create account and auto-confirm email
```

### Test 2: Existing User
```bash
./dev-signin.sh existing@example.com
# Run twice - second time should fall back to OTP
```

### Test 3: Invalid Email
```bash
./dev-signin.sh notanemail
# Should return error: "Valid email required"
```

## Troubleshooting

### "Dev signin is only available in development"
**Solution:** Make sure `NODE_ENV=development` is set when running the app
```bash
NODE_ENV=development npm run dev
```

### "Failed to create user"
**Solution:** Check Supabase credentials and ensure the database is accessible

### "Failed to send magic link"
**Solution:** User already exists and the fallback OTP method failed. Check email settings in Supabase.

### CORS Errors with curl
**Solution:** Add the origin header:
```bash
curl -X POST http://localhost:3000/auth/dev-signin \
  -H "Content-Type: application/json" \
  -H "Origin: http://localhost:3000" \
  -d '{"email": "test@example.com"}'
```

## Files Modified

- ✨ **Created:** `src/app/auth/dev-signin/route.ts` - API endpoint
- ✨ **Modified:** `src/app/auth/actions.ts` - Added `devSignIn` function
- ✨ **Created:** `dev-signin.sh` - CLI helper script

## Reverting Changes

To remove dev signin before production:

```bash
# Remove the dev signin route
rm -rf src/app/auth/dev-signin/

# Remove from actions (manually delete the devSignIn function)
# Remove the shell script
rm dev-signin.sh
```

## Next Steps

- Use dev signin to quickly test your dashboard
- Create test users for different roles/scenarios
- Once development is complete, disable or remove this feature
