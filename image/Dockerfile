# syntax=docker/dockerfile:1

ARG ERPNEXT_VERSION=v16.62.0
FROM frappe/erpnext:${ERPNEXT_VERSION}

ARG HRMS_VERSION=v16.60.2

USER frappe
WORKDIR /home/frappe/frappe-bench
ENV PATH=/home/frappe/.nvm/current/bin:${PATH}

RUN BENCH_DISABLE_UV=1 bench get-app --skip-assets --branch "${HRMS_VERSION}" https://github.com/frappe/hrms.git

# Studio's Vite build imports socketio_port from the bench config.
RUN printf '{"socketio_port": 9000}\n' > sites/common_site_config.json

# The production entrypoint replaces sites/assets with the baked assets tree,
# so rebuild every app and make the combined assets the baked tree.
RUN rm -rf sites/assets \
 && bench build \
 && rm -rf /home/frappe/frappe-bench/assets \
 && mv /home/frappe/frappe-bench/sites/assets /home/frappe/frappe-bench/assets

USER frappe
