BEGIN;

-- ClaimPilot append-oriented audit history.
-- Records are retained independently of claim/document deletion.

CREATE TABLE public.audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID NOT NULL,
    actor_id UUID NOT NULL,
    action VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id VARCHAR(128),
    description VARCHAR(500) NOT NULL,
    outcome VARCHAR(20) NOT NULL DEFAULT 'success',
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),

    CONSTRAINT audit_logs_action_format
        CHECK (action ~ '^[a-z][a-z0-9_.]{1,99}$'),

    CONSTRAINT audit_logs_outcome_valid
        CHECK (outcome IN ('success', 'partial', 'failure')),

    CONSTRAINT audit_logs_metadata_object
        CHECK (jsonb_typeof(metadata) = 'object')
);

CREATE INDEX ix_audit_logs_owner_created
    ON public.audit_logs (owner_id, created_at DESC, id DESC);

CREATE INDEX ix_audit_logs_owner_action_created
    ON public.audit_logs (owner_id, action, created_at DESC);

CREATE INDEX ix_audit_logs_owner_resource
    ON public.audit_logs (owner_id, resource_type, resource_id);

ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;

-- Users may read only events belonging to their own account.
-- There is deliberately no direct INSERT, UPDATE or DELETE policy.
CREATE POLICY audit_logs_select_own
ON public.audit_logs
FOR SELECT
TO authenticated
USING (owner_id = (SELECT auth.uid()));

REVOKE ALL PRIVILEGES
ON TABLE public.audit_logs
FROM PUBLIC, anon, authenticated;

GRANT SELECT
ON TABLE public.audit_logs
TO authenticated;

-- The backend sets this transaction-local flag immediately before
-- calling this function. Direct browser/API inserts are not permitted.
CREATE OR REPLACE FUNCTION public.record_claimpilot_audit_event(
    p_owner_id UUID,
    p_actor_id UUID,
    p_action TEXT,
    p_resource_type TEXT,
    p_resource_id TEXT,
    p_description TEXT,
    p_outcome TEXT,
    p_metadata JSONB DEFAULT '{}'::jsonb
)
RETURNS UUID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = pg_catalog, public
AS $function$
DECLARE
    v_id UUID;
    v_metadata JSONB;
BEGIN
    IF current_setting('claimpilot.audit_writer', true)
       IS DISTINCT FROM 'true' THEN
        RAISE EXCEPTION 'Audit events must be written by the ClaimPilot backend';
    END IF;

    IF auth.uid() IS NULL
       OR p_owner_id IS DISTINCT FROM auth.uid()
       OR p_actor_id IS DISTINCT FROM auth.uid() THEN
        RAISE EXCEPTION 'Audit actor does not match the authenticated user';
    END IF;

    IF p_action IS NULL
       OR p_action !~ '^[a-z][a-z0-9_.]{1,99}$' THEN
        RAISE EXCEPTION 'Invalid audit action';
    END IF;

    IF p_resource_type IS NULL
       OR length(p_resource_type) < 1
       OR length(p_resource_type) > 50 THEN
        RAISE EXCEPTION 'Invalid audit resource type';
    END IF;

    IF p_resource_id IS NOT NULL
       AND length(p_resource_id) > 128 THEN
        RAISE EXCEPTION 'Audit resource identifier is too long';
    END IF;

    IF p_description IS NULL
       OR length(p_description) < 1
       OR length(p_description) > 500 THEN
        RAISE EXCEPTION 'Invalid audit description';
    END IF;

    IF p_outcome NOT IN ('success', 'partial', 'failure') THEN
        RAISE EXCEPTION 'Invalid audit outcome';
    END IF;

    v_metadata := COALESCE(p_metadata, '{}'::jsonb);

    IF jsonb_typeof(v_metadata) <> 'object'
       OR pg_column_size(v_metadata) > 16384 THEN
        RAISE EXCEPTION 'Audit metadata must be an object no larger than 16 KB';
    END IF;

    INSERT INTO public.audit_logs (
        owner_id,
        actor_id,
        action,
        resource_type,
        resource_id,
        description,
        outcome,
        metadata
    )
    VALUES (
        p_owner_id,
        p_actor_id,
        p_action,
        p_resource_type,
        p_resource_id,
        p_description,
        p_outcome,
        v_metadata
    )
    RETURNING id INTO v_id;

    RETURN v_id;
END;
$function$;

-- Do not expose the function to anonymous users or PUBLIC.
REVOKE ALL PRIVILEGES
ON FUNCTION public.record_claimpilot_audit_event(
    UUID, UUID, TEXT, TEXT, TEXT, TEXT, TEXT, JSONB
)
FROM PUBLIC, anon, authenticated;

-- The authenticated backend session may invoke the guarded function.
GRANT EXECUTE
ON FUNCTION public.record_claimpilot_audit_event(
    UUID, UUID, TEXT, TEXT, TEXT, TEXT, TEXT, JSONB
)
TO authenticated;

COMMENT ON TABLE public.audit_logs IS
'ClaimPilot append-oriented audit events. Authenticated users may read only their own records. Writes are restricted to the guarded backend function.';

COMMENT ON FUNCTION public.record_claimpilot_audit_event(
    UUID, UUID, TEXT, TEXT, TEXT, TEXT, TEXT, JSONB
) IS
'Backend-only audit event writer. Requires a transaction-local backend flag and matching authenticated owner and actor IDs.';

COMMIT;