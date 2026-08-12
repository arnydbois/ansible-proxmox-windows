# Ansible Proxmox Windows VM Deployment

Automated deployment and removal of Windows virtual machines on Proxmox VE using Ansible.

## Features

- Proxmox node initialization
- Windows VM deployment
- Windows unattended installation
- VirtIO driver integration
- TPM 2.0 and UEFI configuration
- Multiple network interfaces
- Additional virtual disks
- VM destruction
- Excel-based VM inventory generation

## Project structure

```text
main.yml
playbooks/
roles/
inventory/
vars/
scripts/
files/
```

## Requirements

- Ansible
- Python 3
- Proxmox VE
- `community.proxmox`
- `community.general`
- Python packages listed in `requirements-python.txt`

## Installation

Install the Ansible collections:

```bash
ansible-galaxy collection install -r requirements.yml
```

Install the Python dependencies:

```bash
pip install -r requirements-python.txt
```

Before running the playbooks, create `vars/vars.yml` from `vars/vars.example.yml` and configure your local credentials. The real credentials file is intentionally excluded from Git.

## Usage

Deploy Windows VMs:

```bash
ansible-playbook main.yml
```

or:

```bash
ansible-playbook playbooks/deploy_windows_vms.yml
```

Destroy the VMs defined in the Excel inventory:

```bash
ansible-playbook playbooks/destroy_windows_vms.yml
```

The deployment and destruction playbooks regenerate `vars/vms.yml` from `files/vms.example.xlsx`. `vars/vms.yml` is generated locally and ignored by Git.

## Security

No passwords, KeePass databases, private keys or private infrastructure addresses are included in the published repository. Replace the example inventory and variables with values appropriate for your own environment.
