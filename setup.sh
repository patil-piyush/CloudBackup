#!/bin/bash
# CloudBackup Server - Module 1 Setup Script
# Run this on the VM after SSHing in:
#   chmod +x setup.sh && ./setup.sh

set -e  # exit immediately on any error

echo ""
echo "========================================"
echo "  CloudBackup Server - Module 1 Setup"
echo "========================================"
echo ""

# ── Step 1: System packages ───────────────────────────────────────────────────
echo "[1/6] Installing system packages..."
sudo apt update -qq
sudo apt install -y python3 python3-pip python3-venv git curl postgresql-client

echo "      Python: $(python3 --version)"
echo "      Done."

# ── Step 2: Project folder ────────────────────────────────────────────────────
echo ""
echo "[2/6] Setting up project folder..."
mkdir -p /home/ubuntu/cloudbackup-server
cd /home/ubuntu/cloudbackup-server
echo "      Working in: $(pwd)"

# ── Step 3: Python virtual environment ────────────────────────────────────────
echo ""
echo "[3/6] Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip -q
echo "      Venv active: $(which python)"

# ── Step 4: Install dependencies ─────────────────────────────────────────────
echo ""
echo "[4/6] Installing Python dependencies..."
pip install -r requirements.txt -q
echo "      FastAPI: $(python -c 'import fastapi; print(fastapi.__version__)')"
echo "      SQLAlchemy: $(python -c 'import sqlalchemy; print(sqlalchemy.__version__)')"
echo "      Done."

# ── Step 5: Environment file ──────────────────────────────────────────────────
echo ""
echo "[5/6] Setting up environment file..."
if [ ! -f .env ]; then
    cp .env.example .env
    # Generate a random JWT secret automatically
    JWT_SECRET=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    sed -i "s/change-this-to-a-random-secret-in-production/$JWT_SECRET/" .env
    echo "      .env created with auto-generated JWT secret."
    echo "      IMPORTANT: Edit .env and fill in DATABASE_URL and S3_BUCKET_NAME later."
else
    echo "      .env already exists, skipping."
fi

# ── Step 6: systemd service ───────────────────────────────────────────────────
echo ""
echo "[6/6] Installing systemd service..."
sudo cp cloudbackup.service /etc/systemd/system/cloudbackup.service
sudo systemctl daemon-reload
sudo systemctl enable cloudbackup
echo "      Service installed and enabled."
echo "      Start with: sudo systemctl start cloudbackup"

echo ""
echo "========================================"
echo "  Setup complete!"
echo "========================================"
echo ""
echo "  Next steps:"
echo "  1. Edit .env and set DATABASE_URL (after Module 3)"
echo "  2. Edit .env and set S3_BUCKET_NAME (after Module 2)"
echo "  3. Start the server:"
echo "     source venv/bin/activate"
echo "     uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "  Or start via systemd (after filling .env):"
echo "     sudo systemctl start cloudbackup"
echo "     sudo systemctl status cloudbackup"
echo ""
echo "  Health check:"
echo "     curl http://localhost:8000/health"
echo ""
