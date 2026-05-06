FROM odoo:19.0

USER root

RUN apt-get update && \
    apt-get install -y tar gosu && \
    rm -rf /var/lib/apt/lists/*

RUN pip3 install --break-system-packages pycryptodome
RUN pip3 install --break-system-packages fuzzywuzzy python-Levenshtein

RUN mkdir -p /modules_encrypted /secure_modules /run/secrets

COPY modules_encrypted/*.enc /modules_encrypted/
COPY decrypt.py /decrypt.py
COPY entrypoint.sh /entrypoint.sh

RUN chmod +x /decrypt.py /entrypoint.sh
RUN chown -R odoo:odoo /secure_modules /decrypt.py /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]