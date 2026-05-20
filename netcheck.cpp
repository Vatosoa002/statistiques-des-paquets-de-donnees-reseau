#include <iostream>
#include <sstream>
#include <string>
#include <cstdlib>
#include <stdexcept>

using namespace std;
int main(int argc, char *argv[]){
    if(argc<2){
        cerr << "Usage: " << argv[0] << " <port>" << endl;
        return 1;
    }

    int port;
    try{
        port=stoi(argv[1]);
        if(port<=0 || port>65535) throw out_of_range("port invalide");
    } 
    catch(...){
        cerr << "Erreur: port invalide" << endl;
        return 1;
    }

    string ss_cmd;
    ss_cmd="ss -tuln | grep -q ':"+to_string(port)+" '";
    bool is_active;
    is_active=(system(ss_cmd.c_str())==0);

    string tcpdump_cmd;
    tcpdump_cmd="timeout 3 tcpdump -i any port "+to_string(port)+" 2>&1";

    FILE *fp;
    fp=popen(tcpdump_cmd.c_str(),"r");
    if(!fp){
        cerr << "Erreur: impossible d'executer tcpdump" << endl;
        return 1;
    }

    char buffer[512];
    int packets;
    packets=0;
    while(fgets(buffer,sizeof(buffer),fp)){
        string line(buffer);
        if (line.find("packets captured") != string::npos) {
            istringstream iss(line);
            iss >> packets;
        }
    }
    pclose(fp);

    if(!is_active){
        cout << "Port " << port << " inactif - Paquets : " << packets << endl;
    } 
    else if(packets==0){
        cout << "Port " << port << " possiblement filtre - Paquets : " << packets << endl;
    } 
    else{
        cout << "Paquets : " << packets << endl;
    }

    return 0;
}
