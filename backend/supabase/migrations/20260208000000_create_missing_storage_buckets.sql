-- Create missing storage buckets for image uploads and browser screenshots
-- This migration creates the buckets that are referenced in the code but were missing

BEGIN;

-- Create image-uploads bucket (for vision tool and general image uploads)
INSERT INTO storage.buckets (id, name, public, allowed_mime_types, file_size_limit)
VALUES (
    'image-uploads',
    'image-uploads',
    true,  -- Public bucket for LLM access to images
    ARRAY['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']::text[],
    10485760  -- 10MB limit
)
ON CONFLICT (id) DO UPDATE SET 
    public = true,
    allowed_mime_types = ARRAY['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']::text[],
    file_size_limit = 10485760;

-- Create browser-screenshots bucket (for browser tool screenshots)
INSERT INTO storage.buckets (id, name, public, allowed_mime_types, file_size_limit)
VALUES (
    'browser-screenshots',
    'browser-screenshots',
    false,  -- Private bucket
    ARRAY['image/png', 'image/jpeg', 'image/webp']::text[],
    10485760  -- 10MB limit
)
ON CONFLICT (id) DO UPDATE SET 
    public = false,
    allowed_mime_types = ARRAY['image/png', 'image/jpeg', 'image/webp']::text[],
    file_size_limit = 10485760;

-- RLS policies for image-uploads bucket (public read, authenticated write)
DROP POLICY IF EXISTS "Anyone can view images in image-uploads" ON storage.objects;
DROP POLICY IF EXISTS "Authenticated users can upload to image-uploads" ON storage.objects;
DROP POLICY IF EXISTS "Users can delete their own images in image-uploads" ON storage.objects;
DROP POLICY IF EXISTS "Users can update their own images in image-uploads" ON storage.objects;

CREATE POLICY "Anyone can view images in image-uploads" ON storage.objects
FOR SELECT USING (bucket_id = 'image-uploads');

CREATE POLICY "Authenticated users can upload to image-uploads" ON storage.objects
FOR INSERT WITH CHECK (
    bucket_id = 'image-uploads' 
    AND auth.role() = 'authenticated'
);

CREATE POLICY "Users can delete their own images in image-uploads" ON storage.objects
FOR DELETE USING (
    bucket_id = 'image-uploads' 
    AND auth.role() = 'authenticated'
);

CREATE POLICY "Users can update their own images in image-uploads" ON storage.objects
FOR UPDATE USING (
    bucket_id = 'image-uploads' 
    AND auth.role() = 'authenticated'
);

-- RLS policies for browser-screenshots bucket (private, user-scoped)
DROP POLICY IF EXISTS "Users can upload browser screenshots" ON storage.objects;
DROP POLICY IF EXISTS "Users can view their own browser screenshots" ON storage.objects;
DROP POLICY IF EXISTS "Users can delete their own browser screenshots" ON storage.objects;
DROP POLICY IF EXISTS "Users can update their own browser screenshots" ON storage.objects;

CREATE POLICY "Users can upload browser screenshots" ON storage.objects
FOR INSERT WITH CHECK (
    bucket_id = 'browser-screenshots' 
    AND auth.role() = 'authenticated'
);

CREATE POLICY "Users can view their own browser screenshots" ON storage.objects
FOR SELECT USING (
    bucket_id = 'browser-screenshots' 
    AND auth.role() = 'authenticated'
);

CREATE POLICY "Users can delete their own browser screenshots" ON storage.objects
FOR DELETE USING (
    bucket_id = 'browser-screenshots' 
    AND auth.role() = 'authenticated'
);

CREATE POLICY "Users can update their own browser screenshots" ON storage.objects
FOR UPDATE USING (
    bucket_id = 'browser-screenshots' 
    AND auth.role() = 'authenticated'
);

COMMIT;
