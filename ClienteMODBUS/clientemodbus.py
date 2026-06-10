from pymodbus.client import ModbusTcpClient
from time import sleep
import kivymd
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.config import Config

import os
os.environ["KIVY_GL_BACKEND"] = "sdl2"


class ClienteMODBUS():
    """
    Classe Cliente MODBUS usando pymodbus
    """
    def _conect_server(self, server_ip, porta, scan_time=1):

        """
        Conectar
        """
        # Cria o cliente TCP
        self._cliente = ModbusTcpClient(host=server_ip, port=porta)
        self._scan_time = scan_time
        # Abre a conexão com o servidor MODBUS
        if self._cliente.connect(): return 1
        else: return 0
        
    
    def lerDado(self, tipo, addr):
        """
        Método para leitura de um dado da Tabela MODBUS
        Retorna o valor lido ou None em caso de falha.

        Registradores 1 e 2 exclusivos para float
        """
        
        # Holding Register
        if tipo == 1:
            if addr not in [1, 2]:
                resp = self._cliente.read_holding_registers(address=addr, count=1, device_id=1)
                if resp and not resp.isError():
                    return resp.registers[0]
                return None
            else: 
                # Read
                resp = self._cliente.read_holding_registers(address=1, count=2, device_id=1)
                valor = self._cliente.convert_from_registers(
                    resp.registers,
                    data_type=self._cliente.DATATYPE.FLOAT32,
                )
                if resp and not resp.isError():
                    return valor
                return None
        
        # Holding Register (DIGITAL)
        if tipo == 2:
                resp = self._cliente.read_holding_registers(address=addr, count=1, device_id=1)
                valor = self._cliente.convert_from_registers(
                    resp.registers,
                    data_type=self._cliente.DATATYPE.BITS,
                    )
                if resp and not resp.isError():
                    return valor
                return None       

        # Coil (função 01)
        if tipo == 3:
            resp = self._cliente.read_coils(address=addr, count=1, device_id=1)
            if resp and not resp.isError():
                return resp.bits[0]
            return None

        # Input Register (função 04)
        if tipo == 4:
            resp = self._cliente.read_input_registers(address=addr, count=1, device_id=1)
            if resp and not resp.isError():
                return resp.registers[0]
            return None

        # Discrete Input (função 02)
        if tipo == 5:
            resp = self._cliente.read_discrete_inputs(address=addr, count=1, device_id=1)
            if resp and not resp.isError():
                return resp.bits[0]
            return None

        # Tipo inválido
        return None

    def escreveDado(self, tipo, addr, valor, posicao):
        """
        Método para a escrita de dados na Tabela MODBUS
        Retorna True em caso de sucesso, False em caso de falha.

        Registradores 1 e 2 exclusivos para float
        """
        # Holding Register (função 06 - single)
        
        if tipo == 1:
            if int(addr) not in [1, 2]:
                resp = self._cliente.write_register(address=addr, value=valor, device_id=1)
                return bool(resp and not resp.isError())
            else:
                # Write
                regs = self._cliente.convert_to_registers(
                    valor,
                    data_type=self._cliente.DATATYPE.FLOAT32,
                )
                resp = self._cliente.write_registers(address=1, values = regs, device_id=1)
                return bool(resp and not resp.isError())
        
        if tipo == 2:
                
                resp = self._cliente.read_holding_registers(address=addr, count=1, device_id=1)
                leitura = self._cliente.convert_from_registers(
                    resp.registers,
                    data_type=self._cliente.DATATYPE.BITS
                    )
                leitura[posicao] = bool(valor)
                print(leitura)
                escrita = self._cliente.convert_to_registers(
                    leitura,
                    data_type=self._cliente.DATATYPE.BITS
                    )
                print(escrita)
                resp = self._cliente.write_registers(address=addr, values = escrita, device_id=1)
                return bool(resp and not resp.isError())

        
        # Coil (função 05 - single)
        if tipo == 3:
            # Em coils, valor esperado é 0/1 (False/True)
            resp = self._cliente.write_coil(address=addr, value=bool(valor), device_id=1)
            return bool(resp and not resp.isError())

        # Tipo inválido
        return False



class MyWidget(MDBoxLayout):
       
    def conectar(self, ip, porta):
        self.c = ClienteMODBUS()
        #ClienteMODBUS('localhost',502)
        if self.c._conect_server(ip, porta): self.ids['Result'].text = 'Conexão Realizada com Sucesso'
        else: self.ids['Result'].text = 'Falha na Conexão'
    
    def conf_selec(self, tipo):
        """
        Método para atendimento do usuário
        """
        try:
            
            # scant = input("Digite o tempo de varredura desejado [s]: ")
            # self._scan_time = float(scant)

            addr = self.ids['add_reg_input'].text
                
            # self.ids['Result'].text = 'RESULTADO ==>  FUNCIONANDO'
            
            if(int(addr) < 0 and int(addr) > 5000):
                self.ids['Result'].text = 'Endereço Inexistente'
                self.ids['add_reg_input'].background_color = (1,0,0,1)
            else:
                self.ids['add_reg_input'].background_color = (1,1,1,1)

            if(tipo == 'escrita'):
                posicao = self.ids['Pos_Escrita'].text
                if posicao == '': posicao = '0'
                valor = self.ids['Escrita_input'].text
                if valor == '': 
                    valor = 'vazio'
                    self.ids['Result'].text = 'Digite um valor'
                else:
                    tipo_dado = self.verifica_checkbox(self)
                    if(int(addr) not in [1, 2]):
                        ok = self.c.escreveDado(int(tipo_dado),int(addr),int(valor),int(posicao))
                    else:
                        ok = self.c.ClienteMODBUS.escreveDado(int(tipo_dado),int(addr),float(valor),int(posicao))
                    
                    if ok: self.ids['Result'].text = 'Escrita realizada com sucesso' 
                    else: self.ids['Result'].text = 'Falha na escrita' 



            if(tipo == 'leitura'):
                nvezes = self.ids['N_Leituras'].text
                tipo_dado = self.verifica_checkbox(self)
                if nvezes == '': nvezes = '1'
                if(int(nvezes) <= 0):
                    self.ids['Result'].text = 'O quantidade de leituras deve ser positiva'
                    self.ids['N_Leituras'].background_color = (1,0,0,1)
                else:
                    self.ids['N_Leituras'].background_color = (1,1,1,1)
                    leitura = []
                    for i in range(0, int(nvezes)):
                        leitura.append(f"Leitura {i}: {self.c.lerDado(int(tipo_dado), int(addr))}")
                        sleep(self.c._scan_time)
                        if leitura[i] == None: self.ids['Result'].text = 'Falha na leitura' 
                        else: 
                            self.ids['Result'].text = str(leitura)

                    
                     
        except Exception as e:
            print('Erro no atendimento: ', e.args)
        #finally:
            # Fecha a conexão ao sair
            #self._cliente.close()

    
    def verifica_checkbox(self, instance):
        if(self.ids['op1'].active): return 1
        if(self.ids['op2'].active): return 2
        if(self.ids['op3'].active): return 3
        if(self.ids['op4'].active): return 4
        if(self.ids['op5'].active): return 5


class BasicApp(MDApp):
    def build(self):
        """
        Método para construção do aplicativo com base no widget criado
        """
        # Inicia a interface gráfica
        Config.set('graphics','resizable',True)
        return MyWidget()
      
    
