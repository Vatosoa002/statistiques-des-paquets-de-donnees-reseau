#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char *argv[]){
    if(argc<2){
        fprintf(stderr,"Usage: %s <port>\n",argv[0]);
        return 1;
    }

    int port;
    port=atoi(argv[1]);
    if(port<=0 || port>65535){
        fprintf(stderr,"Erreur: port invalide\n");
        return 1;
    }

    char ss_cmd[256];
    snprintf(ss_cmd,sizeof(ss_cmd),"ss -tuln | grep -q ':%d '",port);
    int is_active;
    is_active=(system(ss_cmd)==0);
    char tcpdump_cmd[256];
    snprintf(tcpdump_cmd,sizeof(tcpdump_cmd),"timeout 3 tcpdump -i any port %d 2>&1",port);

    FILE *fp;
    fp=popen(tcpdump_cmd,"r");
    if(!fp){
        fprintf(stderr,"Erreur: impossible d'exécuter tcpdump\n");
        return 1;
    }

    char line[512];
    int packets;
    packets=0;
    while(fgets(line,sizeof(line),fp)){
        if(strstr(line,"packets captured")){
            sscanf(line,"%d", &packets);
        }
    }
    pclose(fp);

    if(!is_active){
        printf("Port %d inactif — Paquets : %d\n",port,packets);
    } 
    else if(packets==0){
        printf("Port %d possiblement filtre — Paquets : 0\n",port);
    } 
    else{
        printf("Paquets : %d\n", packets);
    }

    return 0;
}
