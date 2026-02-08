import { createClient as createSupabaseClient } from '@supabase/supabase-js';
import { createClient } from '@/lib/supabase/server';
import { NextResponse } from 'next/server';

const DEV_PASSWORD = 'dev-signin-local-only';

function isDevMode(): boolean {
  if (process.env.NODE_ENV === 'development') return true;
  const mode = (process.env.NEXT_PUBLIC_ENV_MODE || '').toLowerCase();
  return mode === 'dev' || mode === 'local';
}

async function parseBody(request: Request): Promise<{ email: string; returnUrl: string; origin: string } | null> {
  const contentType = request.headers.get('content-type') || '';
  if (contentType.includes('application/json')) {
    const body = await request.json();
    const email = body?.email;
    const returnUrl = body?.returnUrl ?? '/dashboard';
    const origin = body?.origin || request.headers.get('origin') || 'http://localhost:3000';
    if (email && typeof email === 'string' && email.includes('@')) {
      return { email: email.toLowerCase().trim(), returnUrl, origin };
    }
    return null;
  }
  if (contentType.includes('form') || contentType.includes('multipart')) {
    const form = await request.formData();
    const email = form.get('email')?.toString();
    const returnUrl = (form.get('returnUrl')?.toString() || '/dashboard').trim();
    const origin = (form.get('origin')?.toString() || request.headers.get('origin') || 'http://localhost:3000').trim();
    if (email && email.includes('@')) {
      return { email: email.toLowerCase().trim(), returnUrl, origin };
    }
    return null;
  }
  return null;
}

// ⚠️ DEVELOPMENT ONLY - Remove or guard in production
export async function POST(request: Request) {
  if (!isDevMode()) {
    return NextResponse.json(
      { error: 'Dev signin is only available in development' },
      { status: 403 }
    );
  }

  const body = await parseBody(request);
  if (!body) {
    return NextResponse.json(
      { error: 'Valid email required' },
      { status: 400 }
    );
  }

  const { email: normalizedEmail, returnUrl, origin } = body;
  const serviceRoleKey = process.env.SUPABASE_SERVICE_ROLE_KEY;

  if (!serviceRoleKey) {
    console.error('Dev signin: SUPABASE_SERVICE_ROLE_KEY is not set');
    return NextResponse.json(
      { error: 'Dev signin not configured (missing service role key)' },
      { status: 500 }
    );
  }

  try {
    const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!;
    const adminSupabase = createSupabaseClient(supabaseUrl, serviceRoleKey, {
      auth: { autoRefreshToken: false, persistSession: false },
    });

    const { data: createData, error: createError } = await adminSupabase.auth.admin.createUser({
      email: normalizedEmail,
      email_confirm: true,
      password: DEV_PASSWORD,
      user_metadata: { dev_signin: true },
    });

    if (!createError) {
      const serverSupabase = await createClient();
      const { error: signInError } = await serverSupabase.auth.signInWithPassword({
        email: normalizedEmail,
        password: DEV_PASSWORD,
      });
      if (signInError) {
        console.error('Dev signin signInWithPassword:', signInError);
        return NextResponse.json(
          { error: 'Session could not be set: ' + signInError.message },
          { status: 500 }
        );
      }
      const target = returnUrl.startsWith('http') ? returnUrl : `${origin.replace(/\/$/, '')}${returnUrl.startsWith('/') ? '' : '/'}${returnUrl}`;
      return NextResponse.redirect(target);
    }

    if (!createError.message?.toLowerCase().includes('already')) {
      return NextResponse.json(
        { error: createError.message || 'Failed to create user' },
        { status: 500 }
      );
    }

    // Bestehenden User per E-Mail finden, temporäres Dev-Passwort setzen, dann mit Passwort anmelden
    // (Magic-Link-Redirect führt bei Supabase zu bad_json, daher kein generateLink.)
    const { data: listData } = await adminSupabase.auth.admin.listUsers({ page: 1, perPage: 1000 });
    const existingUser = listData?.users?.find(
      (u) => u.email?.toLowerCase() === normalizedEmail
    );
    if (!existingUser?.id) {
      return NextResponse.json(
        { error: 'User with this email exists but could not be found (listUsers)' },
        { status: 500 }
      );
    }

    const { error: updateError } = await adminSupabase.auth.admin.updateUserById(existingUser.id, {
      password: DEV_PASSWORD,
    });
    if (updateError) {
      return NextResponse.json(
        { error: 'Could not set dev password: ' + updateError.message },
        { status: 500 }
      );
    }

    const serverSupabase = await createClient();
    const { error: signInError } = await serverSupabase.auth.signInWithPassword({
      email: normalizedEmail,
      password: DEV_PASSWORD,
    });
    if (signInError) {
      return NextResponse.json(
        { error: 'Session could not be set: ' + signInError.message },
        { status: 500 }
      );
    }
    const target = returnUrl.startsWith('http') ? returnUrl : `${origin.replace(/\/$/, '')}${returnUrl.startsWith('/') ? '' : '/'}${returnUrl}`;
    return NextResponse.redirect(target);
  } catch (error) {
    console.error('Dev signin error:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}
