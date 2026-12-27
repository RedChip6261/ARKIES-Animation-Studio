#!/usr/bin/env bash
set -u
for role in "$@"; do
 while ! grep -q "SUPPLEMENTAL END:$role " work/supplemental_cohort.log; do sleep 30; done
 echo "DETAILS START:$role $(date -Is)"
 python src/render_detail_sheets.py "$role" >"work/${role}_final_details.log" 2>&1 || { echo "DETAILS FAIL:$role"; continue; }
 python src/package_selected_role.py "$role" >"work/${role}_final_package.log" 2>&1 || true
 echo "DETAILS END:$role $(date -Is)"
done
