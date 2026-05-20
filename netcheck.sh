#!/bin/bash

if [[ -z "$1" ]]; 
then
    echo "Usage: $0 <port>"
    exit 1
fi

if ! [[ "$1" =~ ^[0-9]+$ ]];
then
    echo "Erreur: le port doit etre un nombre"
    exit 1
fi

if ss -tuln | grep -q ":$1"; then
    status="actif"
else
    status="inactif"
fi

sortie=$(timeout 3 tcpdump -l -i any port $1 2>&1)
nb_paquets=$(echo "$sortie" | grep "packets captured" | awk '{print $1}')
if [[ "$status" == "actif" && "$nb_paquets" -eq 0 ]];
then
    echo "Port $1 possiblement filtre - Paquets : 0"
    exit 0
else
    echo "Port $1 $status - Paquets : $nb_paquets"
    exit 0
fi 