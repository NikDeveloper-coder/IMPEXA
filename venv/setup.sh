#!/bin/bash

# Function to prompt for user input
prompt_for_input() {
    local variable_name="$1"
    local default_value="$2"
    local description="$3"
    local user_input

    read -rp "Enter $description [$default_value]: " user_input
    eval "$variable_name=\"${user_input:-$default_value}\""
}

# Get User Input
echo "--- Django Deployment Script Configuration ---"
echo "Please provide the following details. Press Enter to use the default value."

prompt_for_input "PROJECT_DIR" "/var/www/your_domain.com/html/my_django_project" "the absolute path to your Django project directory"
prompt_for_input "PROJECT_NAME" "myproject" "your Django project's main directory name (where settings.py is)"

VENV_DIR="$PROJECT_DIR/venv"
prompt_for_input "VENV_DIR" "$VENV_DIR" "the absolute path for your Python virtual environment"

prompt_for_input "USER_NAME" "$(whoami)" "your Hostinger SSH username"
prompt_for_input "DOMAIN_OR_IP" "example.com" "your domain name or server IP address (e.g., yourdomain.com)"
prompt_for_input "LETSENCRYPT_EMAIL" "webmaster@example.com" "your email for Let's Encrypt (for important notices)"

echo -e "\n--- Configuration Summary ---"
echo "Project Directory: $PROJECT_DIR"
echo "Project Name: $PROJECT_NAME"
echo "Virtual Environment Directory: $VENV_DIR"
echo "SSH User: $USER_NAME"
echo "Domain/IP: $DOMAIN_OR_IP"
echo "Let's Encrypt Email: $LETSENCRYPT_EMAIL"
read -rp "Does this look correct? (y/N): " confirm_config
if [[ ! "$confirm_config" =~ ^[Yy]$ ]]; then
    echo "Configuration cancelled. Exiting."
    exit 1
fi

# Derived variables
SOCK_FILE="$PROJECT_DIR/$PROJECT_NAME.sock"
NGINX_CONF_FILE="/etc/nginx/sites-available/$PROJECT_NAME"
GUNICORN_SERVICE_FILE="/etc/systemd/system/gunicorn.service"

# Detect package manager
if command -v apt &> /dev/null; then
    PKG_MANAGER="apt"
elif command -v yum &> /dev/null; then
    PKG_MANAGER="yum"
else
    echo "Error: Neither apt nor yum package manager found. Cannot proceed with system package installation."
    exit 1
fi

# System Updates and Python Setup
echo -e "\n--- Updating system and installing Python dependencies ---"
sudo $PKG_MANAGER update -y
sudo $PKG_MANAGER upgrade -y

if [ "$PKG_MANAGER" == "apt" ]; then
    sudo apt install python3 python3-pip python3-venv nginx certbot python3-certbot-nginx -y || { echo "Failed to install APT packages. Exiting."; exit 1; }
elif [ "$PKG_MANAGER" == "yum" ]; then
    sudo yum install python3 python3-pip python3-virtualenv nginx epel-release -y || { echo "Failed to install YUM packages. Exiting."; exit 1; }
    if ! command -v certbot &> /dev/null; then
        echo "Installing Certbot and Nginx plugin via Snap..."
        sudo yum install snapd -y || { echo "Failed to install snapd. Exiting."; exit 1; }
        sudo systemctl enable --now snapd.socket
        sudo ln -s /var/lib/snapd/snap /snap
        snap install core || { echo "Failed to install Snap core. Exiting."; exit 1; }
        snap refresh core
        snap install --classic certbot || { echo "Failed to install Certbot via Snap. Exiting."; exit 1; }
        sudo ln -s /snap/bin/certbot /usr/bin/certbot
        snap set certbot trust-plugin-with-root=ok
        snap install certbot-nginx || { echo "Failed to install Certbot Nginx plugin via Snap. Exiting."; exit 1; }
        sudo snap set certbot security.privileged=true
    fi
fi

# Django Project Setup
echo -e "\n--- Setting up Django project ---"
if [ ! -d "$PROJECT_DIR" ]; then
    echo "Warning: Project directory '$PROJECT_DIR' does not exist."
    read -rp "Press Enter to continue (or Ctrl+C to exit if you need to clone your project)..."
    if [ ! -d "$PROJECT_DIR" ]; then
        echo "Project directory still not found. Exiting."
        exit 1
    fi
fi

cd "$PROJECT_DIR" || { echo "Failed to change directory to $PROJECT_DIR. Exiting."; exit 1; }

echo "Creating virtual environment..."
python3 -m venv "$VENV_DIR"

echo "Activating virtual environment and installing dependencies..."
source "$VENV_DIR/bin/activate"
pip install -r requirements.txt || { echo "Failed to install Python dependencies from requirements.txt. Exiting."; exit 1; }
pip install gunicorn

echo "Running Django migrations..."
python manage.py migrate || { echo "Django migrations failed. Exiting."; exit 1; }

echo "Collecting static files..."
python manage.py collectstatic --noinput || { echo "Collecting static files failed. Exiting."; exit 1; }

deactivate

# Gunicorn Systemd Service Configuration
echo -e "\n--- Configuring Gunicorn systemd service ---"
sudo bash -c "cat > $GUNICORN_SERVICE_FILE <<EOF
[Unit]
Description=gunicorn daemon
After=network.target

[Service]
User=$USER_NAME
Group=www-data
WorkingDirectory=$PROJECT_DIR
ExecStart=$VENV_DIR/bin/gunicorn --workers 3 --bind unix:$SOCK_FILE $PROJECT_NAME.wsgi:application

[Install]
WantedBy=multi-user.target
EOF"

sudo systemctl daemon-reload
sudo systemctl start gunicorn
sudo systemctl enable gunicorn
sudo systemctl status gunicorn --no-pager || { echo "Gunicorn service failed to start or enable. Check status above. Exiting."; exit 1; }

# Nginx Configuration (Temporary for Certbot)
echo -e "\n--- Configuring Nginx for initial setup (HTTP only) ---"
sudo bash -c "cat > $NGINX_CONF_FILE <<EOF
server {
    listen 80;
    server_name $DOMAIN_OR_IP www.$DOMAIN_OR_IP;

    location / {
        include proxy_params;
        proxy_pass http://unix:$SOCK_FILE;
    }
}
EOF"

sudo rm -f "/etc/nginx/sites-enabled/default"
sudo ln -sf "$NGINX_CONF_FILE" "/etc/nginx/sites-enabled/"

sudo nginx -t
if [ $? -ne 0 ]; then
    echo "Nginx configuration test failed for initial setup. Exiting."
    exit 1
fi

sudo systemctl restart nginx
sudo systemctl enable nginx
sudo systemctl status nginx --no-pager || { echo "Nginx service failed to start or enable. Check status above. Exiting."; exit 1; }

# Let's Encrypt SSL Certificate
echo -e "\n--- Obtaining SSL Certificate with Certbot ---"
if [ -d "/etc/letsencrypt/live/$DOMAIN_OR_IP" ]; then
    echo "SSL certificate for $DOMAIN_OR_IP already exists. Attempting renewal."
    sudo certbot renew --nginx --non-interactive --post-hook "systemctl reload nginx" || { echo "Certbot renewal failed. Exiting."; exit 1; }
else
    echo "Obtaining new SSL certificate for $DOMAIN_OR_IP..."
    sudo certbot --nginx -d "$DOMAIN_OR_IP" -d "www.$DOMAIN_OR_IP" --non-interactive --agree-tos --email "$LETSENCRYPT_EMAIL" || { echo "Certbot failed to obtain new certificate. Exiting."; exit 1; }
fi

# Final Nginx Configuration (with HTTPS)
echo -e "\n--- Applying final Nginx configuration with HTTPS ---"
sudo bash -c "cat > $NGINX_CONF_FILE <<EOF
server {
    listen 80;
    server_name $DOMAIN_OR_IP www.$DOMAIN_OR_IP;
    return 301 https://\$host\$request_uri;
}

server {
    listen 443 ssl;
    server_name $DOMAIN_OR_IP www.$DOMAIN_OR_IP;

    ssl_certificate /etc/letsencrypt/live/$DOMAIN_OR_IP/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/$DOMAIN_OR_IP/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    location = /favicon.ico { access_log off; log_not_found off; }
    location /static/ {
        alias $PROJECT_DIR/static/;
        expires 30d;
        add_header Cache-Control "public";
    }

    location /media/ {
        alias $PROJECT_DIR/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:$SOCK_FILE;
    }
}
EOF"

sudo nginx -t
if [ $? -ne 0 ]; then
    echo "Final Nginx configuration test failed. Exiting."
    exit 1
fi

sudo systemctl restart nginx
sudo systemctl status nginx --no-pager || { echo "Nginx service failed to restart. Check status above. Exiting."; exit 1; }

# Firewall (UFW/Firewalld - if available)
echo -e "\n--- Configuring Firewall ---"
if command -v ufw &> /dev/null; then
    sudo ufw allow 'Nginx HTTP'
    sudo ufw allow 'Nginx HTTPS'
    sudo ufw enable
    sudo ufw status verbose
elif command -v firewall-cmd &> /dev/null; then
    sudo firewall-cmd --permanent --add-service=http
    sudo firewall-cmd --permanent --add-service=https
    sudo firewall-cmd --reload
    sudo firewall-cmd --list-all
else
    echo "UFW or Firewalld not found. Please configure your firewall manually if necessary."
fi

echo -e "\n--- Deployment Complete! ---"
echo "Your Django application should now be accessible at https://$DOMAIN_OR_IP"
echo "Remember to manually configure your database if you are not using SQLite."
echo "Also, ensure your Django settings.py is correctly configured for production (DEBUG=False, ALLOWED_HOSTS, database)."
echo "Certbot will automatically renew your SSL certificate."