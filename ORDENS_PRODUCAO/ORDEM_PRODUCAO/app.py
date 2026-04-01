# BACK-END FLASK: ROTAS DA API REST

from flask import Flask, jsonify, request
from flask_cors import CORS 
from database import init_bd, get_connection

# cria uma instancia da aplicação Flask 
app = Flask(__name__, static_folder='static', static_url_path='')

# liberar os cors
CORS(app)

# rota numero 1 - pagina inicial ______________________________________________________________
@app.route('/')
def index():
    # alimentar o arquivo index.html da pasta static
    return app.send_static_file('index.html')
    
# rota numero 2 - status da api ____________________________________________________________________
@app.route('/status')
def status():
    # rota de verificação da api (saúde)_____________________________________________________________
    # retornar um json informando que o servidor esta ativo 
    return jsonify({
        "status": "online",
        "sistema": "sistema de ordem de produção",
        "versao": "1.0.0",
        "mensagem": "ola, fabriva, API funcionando"
    })

# rota numero 3 - listar todas as ORDENS (GET)________________________________________________________
@app.route('/ordens', methods=['GET'])
def listar_ordens():
    ''' 
    listar todas as ordens de produção cadastradas.
    metodos http: GET
    URL: http://localhost:5000/ordens
    retorna: lista de ordens em formato json
    '''
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM ordens ORDER BY id DESC')
    ordens = cursor.fetchall()
    conn.close()
    
    # converte cada row do SQLite em dicionario Python para serializar em JSON
    return jsonify([dict(o) for o in ordens])

#rota por ID - buscar uma ordem especifica pelo ID (GET)______________________________________________
    
@app.route('/ordens/<int:orderm_id>', methods=['GET'])
    
def buscar_ordem(ordem_id):
        '''
        buscar uma unica ordem de produção pelo ID.
        
        parametros de URL:
            -Ordem do ID(it): ID da ordem a ser buscada.
        Retornar:
        200 + JSON da ordem, se for encontrada.
        404 + mensagem de erro, se não existir.
        '''
        conn = get_connection()
        cursor = conn.cursor()
        #o "?" e substituido pelo valor de ordem _id de forma segura
        cursor.execute('SELECT * FROM ordens WHERE id = ?', (ordem_id,))
        ordem = cursor.fetchone() #ele retorna um unico registro ou none
        conn.close()
        
        if ordem is None: 
            return jsonify({'error': f'Ordem {ordem_id}nao encontrada.'}), 404
        return jsonify(dict(ordem)), 200

#rota : Criar nova ordem de produção (POST)________________________________________
@app.route('/ordens', methods={'POST'})
def criar_ordem():
    '''
    criar uma nova ordem de produção a partir dos dados JSN enviados.
    
    bodu esperado (json):
    
    produto (str): Nome do produto - obrigatorio 
    quantidade (int): Quantidade de peças - Obrigatorio, > 0
    status (str): Opicional    - padrão : 'pendente'
    
    
    retorno:
    201: JSON da ordem criado, em caso de sucesso,
    400: mensagem de erro, se dados invalidos 
    
    '''
    dados = request.get_json()
    
    if not dados:
        return jsonify({'erro': 'Body da requisicao ausente ou invalido'}),
    
#verificação de campo obrigatorio (produto)
    produto = dados.get('produto', '').strip()
    if not produto:
        return jsonify({'error': 'Campo "produto" e obrigatorio e nao pode ser vazio.'}), 400
#verificação de campo obrigatorio (quantidade)
    quantidade = dados.get('quantidade')
    if quantidade is None:
        return jsonify({'error': 'campo "quantidade" e obrigatorio.'}), 400
    #verifica se a quantidade e um numero inteiro e positivo
    try:
        quantidade = int(quantidade)
        if quantidade <= 0:
            raise ValueError()
    except(ValueError, TypeError):
        return jsonify({'error': 'Campo "quantidade" deve ser um numero inteiro positivo.'}), 400
    #status ("pendente, em andamento, concluido,) - opcional
    status_validos = ['pendente','em andamento','concluido']
    status = dados.get('status', 'pendete')
    if status not in status_validos:
        return jsonify({'error': f'status invalidos. Use {status_validos}'}), 400
    #inserção dos dados no banco
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO ordens (produto, quantidade, status) VALUES (?, ?, ?)',
        (produto, quantidade, status)    
    )
    conn.commit()
    
    #recuperando o ID que e gerado automaticamente pelo banco 
    novo_id = cursor.lastrowid
    conn.close()
    
    #buscar o registros que foi recem-criado
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM ordens WHERE id = ?', (novo_id,))
    nova_ordem = cursor.fetchone()
    conn.close()
    #201 - Retornar "created" com o registro completo
    return jsonify(dict(nova_ordem)), 201
    
# ponto de partida--------------------------------------------------------------------  

if __name__ == '__main__':
    init_bd()
    app.run(debug=True, host='0.0.0.0', port=5000)
