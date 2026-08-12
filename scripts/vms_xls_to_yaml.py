
import pandas as pd
import yaml
import os



# ================================
# Lecture feuille Windows (licences)
# ================================

# Récupérer le chemin absolu du script
base_dir = os.path.dirname(os.path.abspath(__file__))
vms_excel_path = os.path.join(base_dir, "../files/vms.example.xlsx")


df_win = pd.read_excel(
    vms_excel_path,
    sheet_name="Windows", # Sélectionner la feuille Windows
    header=2,      # La ligne 3 contient les en-têtes
    usecols="B:D"  # Ignorer la colonne A
)

# Nettoyer les noms de colonnes
df_win.columns = df_win.columns.str.strip()

# Initialiser les variables
windows_ver = []

for _, row in df_win.iterrows():
    
    windows_licence = {
        "windows_name": str(row["Nom"]),
        "windows_key": str(row["Licence Key"]),
    }
    windows_ver.append(windows_licence)


# ================================
# Lecture feuille ProMox
# ================================
df = pd.read_excel(
    vms_excel_path,
    sheet_name="VM_ProxMox", # Sélectionner la feuille Windows
    header=2,      # La ligne 3 contient les en-têtes
    usecols="B:Z"  # Ignorer la colonne A
)

# Nettoyer les noms de colonnes
df.columns = df.columns.str.strip()

# Renommer colonnes pour simplifier
df = df.rename(columns={
    "Noeud ProxMox": "proxmox_node",    
    "Nom": "vm_name",
    "Type": "vm_os",
    "OS Version" : "vm_os_version",
    "ID Promox": "vm_id",
    "Demarrage Auto": "vm_onboot",   
    "CPU": "vm_cpu",
    "CPU Socket": "vm_cpu_sockets",    
    "CPU Type": "vm_cpu_type", 
    "Mémoire": "vm_memory",
    "Machine": "vm_machine",
    "Bios": "vm_bios",
    "TPM": "vm_tpm_version",
    "Agent Quemu": "vm_agent",
    "Graphic Card": "vm_vga",
    "Controleur Disque": "vm_scsi_controller",    
    "Emplacement VM": "vm_storage",
    "Nom Disque": "vm_disk_name",
    "Format Disque": "vm_disk_format",   
    "Taille Disque": "vm_disk_size",
    "Bridge Reseau": "vm_net_bridge",
    "IP": "vm_net_ip",
    "Prefix": "vm_net_prefix",
    "Passrelle": "vm_net_gateway",
    "DNS": "vm_net_dns"
})


# ================================
# Construction des VMs en YAML
# ================================

# Initialiser les variables
vms = {}
current_vm = None
current_node = None
vm_node = None

for _, row in df.iterrows():

    # Détection du noeud (propagation comme Excel)
    if pd.notna(row["proxmox_node"]):
        current_node = str(row["proxmox_node"])
        
        if current_node not in vms:
            vms[current_node] = []

    # Nouvelle VM si Nom présent dans la colonne "Nom"
    if pd.notna(row["vm_name"]):

        # Sauvegarder VM précédente
        if current_vm and vm_node:
            vms[vm_node].append(current_vm)

        # on recupére la cléf de licence issue du tableau
        vm_os_key = None

        # Parcourir les versions Windows disponibles
        for win in windows_ver:
            if str(row["vm_os_version"]).lower() in win["windows_name"].lower():  # Ignorer la casse
                vm_os_key = win["windows_key"]
                break  # on sort dès qu'on trouve la première correspondance

        # Sélectionner le type de système
        os_map = {
            "windows": "win11",
            "linux": "l26"
        }
        vm_os = os_map.get(str(row["vm_os"]).lower(), "other")
        
        vm_node = current_node
        
        # Nouvelle VM
        current_vm = {
            "proxmox_node": current_node,
            "vm_name": str(row["vm_name"]),
            "vm_os_version": str(row["vm_os_version"]),
            "vm_os_key": vm_os_key,
            "vm_id": int(row["vm_id"]),
            "vm_onboot": str(row["vm_onboot"]),
            "vm_cpu": int(row["vm_cpu"]),
            "vm_cpu_sockets": int(row["vm_cpu_sockets"]),
            "vm_cpu_type": str(row["vm_cpu_type"]),
            "vm_memory": int(row["vm_memory"]),
            "vm_os": vm_os,
            "vm_machine": str(row["vm_machine"]),
            "vm_bios": str(row["vm_bios"]),
            "vm_efidisk_storage": str(row["vm_storage"]),
            "vm_tpm_storage": str(row["vm_storage"]),
            "vm_tpm_version": float(row["vm_tpm_version"]),
            "vm_agent": 1 if str(row["vm_agent"]).lower() == "true" else 0,
            "vm_vga": str(row["vm_vga"]),
            "vm_scsi_controller": str(row["vm_scsi_controller"]),
            "vm_disks": [],
            "vm_network": []
        }

    # Ajouter les disques
    if current_vm and pd.notna(row["vm_disk_name"]):

        disk_size = str(row["vm_disk_size"]).replace("G", "")
        
        disk = {
            "id": str(row["vm_disk_name"]),
            "storage": str(row["vm_storage"]),
            "size": int(disk_size),
            "format": str(row["vm_disk_format"]),
            "cache": "writeback",
            "discard": "on",
            "iothread": 1
        }

        current_vm["vm_disks"].append(disk)

    # Ajouter les cartes réseau
    if current_vm and pd.notna(row["vm_net_bridge"]):
     
        network = {
            "bridge": str(row["vm_net_bridge"]),
            "model": "virtio",
            "ip": str(row["vm_net_ip"]),
            "prefixLength": int(row["vm_net_prefix"]),
            "gateway": str(row["vm_net_gateway"]),
            "dns": str(row["vm_net_dns"])
        }

        current_vm["vm_network"].append(network)


# Ajouter la dernière VM
if current_vm and vm_node:
    vms[vm_node].append(current_vm)


# ================================
# Exporter le YAML
# ================================
data_vm = {"vms": vms}

vms_yml_path = os.path.join(base_dir, "../vars/vms.yml")
# Écrire un en-tête de documentation personnalisé
with open(vms_yml_path, "w") as f:   
    f.write("#================================================================================================================\n")
    f.write("# Name : vms.yml\n")
    f.write("# Version : 1.0\n")  
    f.write("# Author : GASTIGER Arnaud\n")
    f.write("# Description : contain vms promox variable\n")
    f.write("#\n")
    f.write("# Use : Generated automatically by the deployment playbook\n")
    f.write("# link :\n")
    f.write("# CyberReference : none\n")
    f.write("# Cyberlist : none\n")    
    f.write("#================================================================================================================\n\n\n")

    yaml.dump(data_vm, f, sort_keys=False, allow_unicode=True)
    

print("YAML généré correctement")