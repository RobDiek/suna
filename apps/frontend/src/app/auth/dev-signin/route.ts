import { createAdminClient } from '@/lib/supabase/admin'
import { NextResponse } from 'next/server'

export async function POST(request: Request) {
    // Safety check: Only work in development
    if (process.env.NEXT_PUBLIC_ENV_MODE !== 'local') {
        return NextResponse.json({ error: 'Forbidden: Only available in local development' }, { status: 403 })
    }

    try {
        const { email } = await request.json()
        if (!email) {
            return NextResponse.json({ error: 'Email is required' }, { status: 400 })
        }

        const supabase = await createAdminClient()

        // Generate magic link with admin API
        const { data, error } = await supabase.auth.admin.generateLink({
            type: 'magiclink',
            email: email.toLowerCase(),
            options: {
                redirectTo: 'http://localhost:3000/auth/callback?returnUrl=/dashboard'
            }
        })

        if (error) {
            return NextResponse.json({ error: error.message }, { status: 500 })
        }

        return NextResponse.json({
            success: true,
            userId: data.user?.id,
            loginLink: data.properties.action_link,
            message: 'Login link generated.'
        })

    } catch (err: any) {
        return NextResponse.json({ error: err.message }, { status: 500 })
    }
}
