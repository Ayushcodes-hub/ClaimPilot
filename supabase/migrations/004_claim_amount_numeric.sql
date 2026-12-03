BEGIN;

ALTER TABLE public.claims
    ALTER COLUMN claimed_amount TYPE NUMERIC(14,2)
    USING ROUND(COALESCE(claimed_amount, 0)::numeric, 2);

ALTER TABLE public.claims
    ALTER COLUMN claimed_amount SET DEFAULT 0.00;

COMMIT;
