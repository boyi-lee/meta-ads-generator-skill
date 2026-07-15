# Migration

Legacy `/meta-ads-generator <url>` remains supported as a natural-language trigger. Its safe default now infers Funnel for confirmation, discovers product candidates, requires exact identity resolution, proposes distinct concepts, and stops before API generation if product evidence is insufficient.

Legacy `backend` configuration is replaced by `generation_backend` and `verification_backend`. Move credentials to environment variables; do not migrate any key into the new config.
