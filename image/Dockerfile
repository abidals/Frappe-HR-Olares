# syntax=docker/dockerfile:1

ARG ERPNEXT_VERSION=v16.62.0
ARG HRMS_VERSION=v16.60.2

# Build the architecture-independent Frappe HR assets natively on the build
# host. This avoids running esbuild under QEMU when the target differs from
# the build platform.
FROM --platform=$BUILDPLATFORM frappe/erpnext:${ERPNEXT_VERSION} AS assets

ARG HRMS_VERSION

USER frappe
WORKDIR /home/frappe/frappe-bench
ENV PATH=/home/frappe/.nvm/current/bin:${PATH}

RUN BENCH_DISABLE_UV=1 bench get-app --skip-assets --branch "${HRMS_VERSION}" https://github.com/frappe/hrms.git

# Studio's Vite build imports socketio_port from the bench config.
RUN printf '{"socketio_port": 9000}\n' > sites/common_site_config.json

RUN rm -rf sites/assets \
 && bench build --app hrms \
 && python3 - <<'PY'
import json
import os

built = "/home/frappe/frappe-bench/sites/assets"
out = "/home/frappe/frappe-bench/hrms-assets"
os.makedirs(out, exist_ok=True)

for name in ("assets.json", "assets-rtl.json"):
    src = os.path.join(built, name)
    entries = json.load(open(src)) if os.path.exists(src) else {}
    filtered = {
        key: value
        for key, value in entries.items()
        if key.startswith("hrms.") or value.startswith("/assets/hrms/")
    }
    with open(os.path.join(out, name), "w") as f:
        json.dump(filtered, f, indent=1)
    print(f"{name}: kept {len(filtered)} HRMS asset entries")
PY

# Install Frappe HR for the target platform and graft in the prebuilt assets.
FROM frappe/erpnext:${ERPNEXT_VERSION}

ARG HRMS_VERSION

# The stock template hardcodes the Origin header to the internal site name,
# which the realtime service rejects when the app is served from a public
# Olares hostname. Use the incoming forwarded scheme and Host instead.
USER root
RUN sed -i 's|proxy_set_header Origin .*|proxy_set_header Origin $proxy_x_forwarded_proto://$host;|' /templates/nginx/frappe.conf.template

USER frappe
WORKDIR /home/frappe/frappe-bench
ENV PATH=/home/frappe/.nvm/current/bin:${PATH}

RUN BENCH_DISABLE_UV=1 bench get-app --skip-assets --branch "${HRMS_VERSION}" https://github.com/frappe/hrms.git

COPY --from=assets /home/frappe/frappe-bench/apps/hrms/hrms/public/ /home/frappe/frappe-bench/apps/hrms/hrms/public/
COPY --from=assets /home/frappe/frappe-bench/apps/hrms/hrms/www/ /home/frappe/frappe-bench/apps/hrms/hrms/www/
COPY --from=assets /home/frappe/frappe-bench/apps/frappe/frappe/public/dist/page-island/ /home/frappe/frappe-bench/apps/frappe/frappe/public/dist/page-island/
COPY --from=assets /home/frappe/frappe-bench/hrms-assets/assets.json /tmp/hrms-assets.json
COPY --from=assets /home/frappe/frappe-bench/hrms-assets/assets-rtl.json /tmp/hrms-assets-rtl.json

# Keep the target base image's frappe/erpnext assets and assets.json intact:
# their hashes differ between amd64 and arm64. Merge only the HRMS entries
# built in the assets stage, then expose the HRMS public dir as /assets/hrms.
RUN ln -s /home/frappe/frappe-bench/apps/hrms/hrms/public /home/frappe/frappe-bench/assets/hrms \
 && python3 - <<'PY'
import json
import os

assets = "/home/frappe/frappe-bench/assets"
for name, src in (
    ("assets.json", "/tmp/hrms-assets.json"),
    ("assets-rtl.json", "/tmp/hrms-assets-rtl.json"),
):
    path = os.path.join(assets, name)
    with open(path) as f:
        merged = json.load(f)
    with open(src) as f:
        merged.update(json.load(f))
    with open(path, "w") as f:
        json.dump(merged, f, indent=1)
PY
