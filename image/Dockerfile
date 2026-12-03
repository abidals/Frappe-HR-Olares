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
import shutil

base = "/home/frappe/frappe-bench/assets"
built = "/home/frappe/frappe-bench/sites/assets"

for name in ("assets.json", "assets-rtl.json"):
    with open(os.path.join(base, name)) as f:
        merged = json.load(f)
    with open(os.path.join(built, name)) as f:
        merged.update(json.load(f))
    with open(os.path.join(base, name), "w") as f:
        json.dump(merged, f, indent=1)

for name in ("css", "js", "locale"):
    shutil.copytree(os.path.join(built, name), os.path.join(base, name), dirs_exist_ok=True)

shutil.rmtree(built)
PY

# Install Frappe HR for the target platform and graft in the prebuilt assets.
FROM frappe/erpnext:${ERPNEXT_VERSION}

ARG HRMS_VERSION

USER frappe
WORKDIR /home/frappe/frappe-bench
ENV PATH=/home/frappe/.nvm/current/bin:${PATH}

RUN BENCH_DISABLE_UV=1 bench get-app --skip-assets --branch "${HRMS_VERSION}" https://github.com/frappe/hrms.git

COPY --from=assets /home/frappe/frappe-bench/apps/hrms/hrms/public/ /home/frappe/frappe-bench/apps/hrms/hrms/public/
COPY --from=assets /home/frappe/frappe-bench/apps/hrms/hrms/www/ /home/frappe/frappe-bench/apps/hrms/hrms/www/
COPY --from=assets /home/frappe/frappe-bench/apps/frappe/frappe/public/dist/page-island/ /home/frappe/frappe-bench/apps/frappe/frappe/public/dist/page-island/
COPY --from=assets /home/frappe/frappe-bench/assets/assets.json /home/frappe/frappe-bench/assets/assets.json
COPY --from=assets /home/frappe/frappe-bench/assets/assets-rtl.json /home/frappe/frappe-bench/assets/assets-rtl.json
COPY --from=assets /home/frappe/frappe-bench/assets/locale/ /home/frappe/frappe-bench/assets/locale/

RUN rm -rf /home/frappe/frappe-bench/assets/frappe /home/frappe/frappe-bench/assets/erpnext \
 && ln -s /home/frappe/frappe-bench/apps/frappe/frappe/public /home/frappe/frappe-bench/assets/frappe \
 && ln -s /home/frappe/frappe-bench/apps/erpnext/erpnext/public /home/frappe/frappe-bench/assets/erpnext \
 && ln -s /home/frappe/frappe-bench/apps/hrms/hrms/public /home/frappe/frappe-bench/assets/hrms
