#!/bin/bash
set -e

echo "🔐 Decrypting module into RAM..."
python3 /decrypt.py

echo "🚀 Starting Odoo..."
exec gosu odoo /usr/bin/odoo \
    --addons-path=/secure_modules \
    --db_host=db \
    --db_port=5432 \
    --db_user=odoo \
    --db_password=odoo_secure_password_123 \
    --http-port=8069