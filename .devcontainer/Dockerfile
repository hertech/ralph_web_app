FROM mcr.microsoft.com/devcontainers/python:3.14-trixie

# Use bash with pipefail
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

# Install additional dependencies that may be needed
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    git \
    vim \
    ripgrep \
    fd-find \
    docker-cli \
    iputils-ping \
    nodejs npm \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=$USER_UID
# When using the MS image these already exist
#RUN groupadd --gid $USER_GID $USERNAME \
#    && useradd --uid $USER_UID --gid $USER_GID -m $USERNAME
# install the Cline CLI agent
RUN npm install -g cline

USER $USERNAME

# Security hardening script – sourced from .bashrc before the interactive guard
# See the "VS Code IPC hardening" section for why this is needed
RUN mkdir -p /home/vscode/.config && cat << 'HARDEN' > /home/vscode/.config/security-harden.sh
unset VSCODE_IPC_HOOK_CLI VSCODE_GIT_IPC_HANDLE GIT_ASKPASS \
      VSCODE_GIT_ASKPASS_MAIN VSCODE_GIT_ASKPASS_NODE VSCODE_GIT_ASKPASS_EXTRA_ARGS \
      REMOTE_CONTAINERS_IPC REMOTE_CONTAINERS_SOCKETS REMOTE_CONTAINERS_DISPLAY_SOCK \
      WAYLAND_DISPLAY
export BROWSER= SSH_AUTH_SOCK= GPG_AGENT_INFO=
HARDEN

RUN sed -i '1i source ~/.config/security-harden.sh 2>/dev/null || true' ~/.bashrc

# Upgrade pip
RUN pip install --upgrade pip

# Set working directory
WORKDIR /app

# Create non-root user for running the application
#RUN useradd -m -s /bin/bash developer

# Change to non-root user
#USER developer

# Expose FastAPI default port
EXPOSE 8000

# Default command
#CMD ["uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"]
# From https://www.danieldemmel.me/blog/coding-agents-in-secured-vscode-dev-containers
CMD ["sleep", "infinity"]