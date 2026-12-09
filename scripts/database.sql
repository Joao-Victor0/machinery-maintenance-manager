-- SCHEMA do Banco de Dados Relacional
-- Projeto de Gerenciamento de Manutenção Preditiva de Máquinas Industriais

-- Habilitando as chaves estrangeiras
PRAGMA foreign_keys = ON;

-- Máquina a ser avaliada
CREATE TABLE IF NOT EXISTS maquina(
    codigo_maquina VARCHAR(30) NOT NULL,
    modelo VARCHAR(30) NOT NULL,
    setor VARCHAR(30) NOT NULL,

    CONSTRAINT pk_codigo_maquina PRIMARY KEY(codigo_maquina)
);


-- Histórico de manutenção da máquina
CREATE TABLE IF NOT EXISTS historico_manutencao(
    codigo_manutencao VARCHAR(30) NOT NULL,
    codigo_maquina VARCHAR(30) NOT NULL,
    data_manutencao DATE NOT NULL,
    tipo_intervencao VARCHAR(30) NOT NULL,
    observacao VARCHAR(255) NOT NULL,

    CONSTRAINT pk_codigo_manutencao PRIMARY KEY (codigo_manutencao),
    CONSTRAINT fk_hist_codigo_maquina FOREIGN KEY (codigo_maquina) REFERENCES maquina(codigo_maquina)
);


-- Rolamentos da Máquina
CREATE TABLE IF NOT EXISTS rolamento(
    id_rolamento INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_maquina VARCHAR(30) NOT NULL,
    modelo VARCHAR(30) NOT NULL,
    BPFO FLOAT NOT NULL,
    BPFI FLOAT NOT NULL,
    BSF FLOAT NOT NULL,
    FTF FLOAT NOT NULL,

    CONSTRAINT fk_rol_codigo_maquina FOREIGN KEY (codigo_maquina) REFERENCES maquina(codigo_maquina)
);


-- Sensor acoplado a máquina
CREATE TABLE IF NOT EXISTS sensor(
    codigo_sensor VARCHAR(30) NOT NULL,
    codigo_maquina VARCHAR(30) NOT NULL,
    modelo VARCHAR(30) NOT NULL,

    CONSTRAINT pk_codigo_sensor PRIMARY KEY (codigo_sensor),
    CONSTRAINT fk_sensor_codigo_maquina FOREIGN KEY (codigo_maquina) REFERENCES maquina(codigo_maquina)
);


-- Representa a saída do sensor
CREATE TABLE IF NOT EXISTS leitura(
    id_leitura INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_sensor VARCHAR(30) NOT NULL,
    timestamp_leitura DATETIME NOT NULL,
    taxa_amostragem FLOAT NOT NULL,
    caminho_arquivo VARCHAR(1000) NOT NULL,
    status_processamento VARCHAR(30) NOT NULL,

    CONSTRAINT fk_leitura_codigo_sensor FOREIGN KEY (codigo_sensor) REFERENCES sensor(codigo_sensor)
);


-- Representa a ordem de serviço
CREATE TABLE IF NOT EXISTS diagnostico( 
    codigo_diagnostico VARCHAR(30) NOT NULL,
    id_leitura INTEGER NOT NULL,
    parecer_tecnico VARCHAR(100) NOT NULL,

    CONSTRAINT pk_codigo_diagnostico PRIMARY KEY (codigo_diagnostico),
    CONSTRAINT fk_diagnostico_id_leitura FOREIGN KEY (id_leitura) REFERENCES leitura(id_leitura)
);