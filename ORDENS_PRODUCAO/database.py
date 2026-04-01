# CRIAÇÃO E CONFIGURAÇÃO DO BANCO DE SQLITE
import sqlite3

# constante com o nome do arquivo de banco de dados
# o arquivo será criado durante a primeira execução
bd_ordem = 'ordens.db'

def get_connection():
    '''
    Cria e retorna uma conexão com o banco de dados com SQLite 
    
    A propriedade row_factory permite acessar as colunas pelo nome 
    (Ex: ordem['produto'] em vez de pelo índice Ex: ordem[1])

    Retorna:
    sqlite3.Connection: objeto de conexão com o banco de dados.
    '''
    # CORREÇÃO 1: connect escrito corretamente
    conn = sqlite3.connect(bd_ordem) 
    conn.row_factory = sqlite3.Row
    return conn

def init_bd():
    '''
    Inicializa o banco de dados criando a tabela 'ordens' se ela ainda não existir.
    Seguro para chamar múltiplas vezes. 
    '''
    conn = get_connection()
    
    # Cursor() vai permitir executar comandos SQL 
    cursor = conn.cursor()
    
    # IF NOT EXISTS garante que o comando não falhe se a tabela já existir 
    # CORREÇÃO 2: AUTOINCREMENT escrito corretamente
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ordens(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            status TEXT DEFAULT 'Pendente',
            criado_em TEXT DEFAULT(datetime('now', 'localtime'))
        )
    ''')
    
    # CORREÇÃO 3: Indentação arrumada (tudo isso agora faz parte do init_bd)
    # commit() salva alterações no arquivo .db
    conn.commit()

    # close() libera a conexão (boa prática)
    conn.close()

    print("Banco de dados inicializado com sucesso!") 
  
# Executa a função
init_bd()