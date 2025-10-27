import json
import os
import re
import time
from datetime import datetime

# ---------- Configurações ----------
database = "data.json"

# ---------- Funções de Persistência ----------
def load_data():
    if not os.path.exists(database):
        return {"usuarios": [], "turmas": []}
    try:
        with open(database, 'r', encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"usuarios": [], "turmas": []}

def save_data(data):
    with open(database, 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ---------- Funções Auxiliares ----------
def calcular_idade(data_nascimento):
    hoje = datetime.now()
    nascimento = datetime.strptime(data_nascimento, "%d/%m/%Y")
    idade = hoje.year - nascimento.year - ((hoje.month, hoje.day) < (nascimento.month, nascimento.day))
    return idade

def get_usuario_por_id(data, user_id):
    return next((u for u in data["usuarios"] if u["id"] == user_id), None)

def get_turma_por_id(data, turma_id):
    return next((t for t in data["turmas"] if t["id"] == turma_id), None)

# ---------- Cadastro de Usuário ----------
def cadastro_usuario(data):
    print("\n=== Cadastro de Usuário ===")
    while True:
        nome = input("Nome completo: ").strip().title()
        if not nome:
            print("O nome não pode estar vazio.")
            continue

        while True:
            email = input("Email: ").strip()
            if re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
                break
            print("Email inválido. Tente novamente (ex: usuario@gmail.com).")

        while True:
            cpf = input("CPF (apenas números): ").strip()
            if cpf.isdigit() and len(cpf) == 11:
                break
            print("CPF inválido. Deve conter exatamente 11 dígitos numéricos.")

        while True:
            telefone = input("Telefone (ex: 11999999999): ").strip()
            if re.match(r'^\d{10,11}$', telefone):
                break
            print("Telefone inválido. Digite apenas números, com DDD (ex: 11999999999).")

        while True:
            data_nasc = input("Data de nascimento (DD/MM/AAAA): ").strip()
            try:
                idade = calcular_idade(data_nasc)
                break
            except ValueError:
                print("Data inválida. Use o formato DD/MM/AAAA.")

        while True:
            senha = input("Senha: ").strip()
            if re.match(r'^(?=.*[A-Z])(?=.*[\W_]).{8,}$', senha):
                break
            print("Senha inválida. Deve ter pelo menos 8 caracteres, 1 letra maiúscula e 1 caractere especial.")

        break

    tipo = input("(Aluno / Professor): ").strip().lower()
    if tipo not in ["aluno", "professor"]:
        print("Tipo inválido! Cadastro cancelado.")
        return

    novo_usuario = {
        "id": len(data["usuarios"]) + 1,
        "email": email,
        "nome": nome,
        "cpf": cpf,
        "telefone": telefone,
        "data_nascimento": data_nasc,
        "idade": idade,
        "senha": senha,
        "tipo": tipo,
        "turmas": []
    }

    data["usuarios"].append(novo_usuario)
    save_data(data)
    print(f"\nUsuário {nome} cadastrado com sucesso!\n")

# ---------- Login ----------
def login(data):
    print("\n=== Login ===")
    email = input("Email: ")
    senha = input("Senha: ")

    usuario = next((u for u in data["usuarios"] if u["email"] == email and u["senha"] == senha), None)
    if usuario:
        print(f"\nLogin bem-sucedido! Bem-vindo(a), {usuario['nome']}.\n")
        if usuario["tipo"] == "aluno":
            area_aluno(usuario, data)
        else:
            area_professor(usuario, data)
    else:
        print("Usuário não cadastrado ou senha incorreta.\n")

# ---------- Área do Aluno ----------
def area_aluno(usuario, data):
    while True:
        print("\n=== Área do Aluno ===")
        print("1. Ver conteúdos")
        print("2. Ver turmas")
        print("3. Cancelar matrícula")
        print("4. Responder questionários")
        print("5. Minhas Notas")
        print("0. Sair")
        opcao = input("Escolha: ")

        if opcao == '1':
            ver_conteudos_aluno(usuario, data)
        elif opcao == '2':
            ver_turmas_aluno(usuario, data)
        elif opcao == '3':
            cancelar_matricula(usuario, data)
        elif opcao == '4':
            responder_questionarios_aluno(usuario, data)
        elif opcao == '5':
            ver_notas_aluno(usuario, data)
        elif opcao == '0':
            print('')
            break
        else:
            print("Opção inválida!\n")

def ver_turmas_aluno(usuario, data):
    turmas_aluno = [t for t in data["turmas"] if usuario["id"] in t.get("alunos", [])]
    if not turmas_aluno:
        print("Você ainda não está matriculado em nenhuma turma.\n")
        return

    print("\n=== Minhas Turmas ===")
    for t in turmas_aluno:
        prof = get_usuario_por_id(data, t["professor"])
        nome_prof = prof["nome"] if prof else "Desconhecido"
        print(f"ID: {t['id']} | Nome: {t['nome']} | Professor: {nome_prof}")

def cancelar_matricula(usuario, data):
    turmas_aluno = [t for t in data["turmas"] if usuario["id"] in t.get("alunos", [])]
    if not turmas_aluno:
        print("Você não está matriculado em nenhuma turma.\n")
        return

    print("\n=== Cancelar Matrícula ===")
    for t in turmas_aluno:
        print(f"{t['id']} - {t['nome']}")

    try:
        id_turma = int(input("Digite o ID da turma que deseja sair: "))
        turma = get_turma_por_id(data, id_turma)
    except ValueError:
        print("ID inválido.")
        return

    if not turma or usuario["id"] not in turma["alunos"]:
        print("Você não está matriculado nesta turma.\n")
        return

    confirmar = input(f"Tem certeza que deseja sair da turma '{turma['nome']}'? (S/N): ").lower()
    if confirmar == 's':
        turma["alunos"].remove(usuario["id"])
        if id_turma in usuario.get("turmas", []):
            usuario["turmas"].remove(id_turma)
        save_data(data)
        print(f"Você saiu da turma '{turma['nome']}'.\n")
    else:
        print("Ação cancelada.\n")

def ver_conteudos_aluno(usuario, data):
    turmas_aluno = [t for t in data["turmas"] if usuario["id"] in t.get("alunos", [])]
    if not turmas_aluno:
        print("Você ainda não está matriculado em nenhuma turma.\n")
        return

    print("\n=== Suas Turmas ===")
    for t in turmas_aluno:
        print(f"{t['id']} - {t['nome']}")

    try:
        id_turma = int(input("Digite o ID da turma para ver conteúdos: "))
        turma = get_turma_por_id(data, id_turma)
    except ValueError:
        print("ID inválido.\n")
        return

    if not turma or usuario["id"] not in turma.get("alunos", []):
        print("Turma não encontrada ou você não está matriculado nela.\n")
        return

    if not turma.get("conteudos"):
        print("Nenhum conteúdo disponível nesta turma.\n")
        return

    print(f"\n=== Conteúdos de {turma['nome']} ===")
    for c in turma["conteudos"]:
        print(f"Título: {c.get('titulo', 'Sem título')}")
        if 'texto' in c:
            print(f"Conteúdo:\n{c['texto']}")
        else:
            print(f"Descrição: {c.get('descricao', 'Sem descrição')}")
            print(f"Tipo: {c.get('tipo', 'desconhecido')}")
            if c.get('link'):
                print(f"Link: {c['link']}")
        print("-" * 40)


def responder_questionarios_aluno(usuario, data):
    turmas = [t for t in data["turmas"] if usuario["id"] in t.get("alunos", [])]
    if not turmas:
        print("Você não está em nenhuma turma.\n")
        return

    print("\n=== Questionários Disponíveis ===")
    for t in turmas:
        qlist = t.get("questionarios", [])
        if qlist:
            print(f"\nTurma {t['id']} - {t['nome']}:")
            for q in qlist:
                # mostra id e título
                print(f"  - {q['id']}: {q['titulo']} (Questões: {len(q.get('perguntas', []))})")
        else:
            print(f"\nTurma {t['id']} - {t['nome']}: Nenhum questionário disponível.")

    try:
        id_turma = int(input("\nDigite o ID da turma para responder um questionário (ou 0 para cancelar): "))
    except ValueError:
        print("ID inválido.")
        return
    if id_turma == 0:
        return

    turma = next((t for t in turmas if t["id"] == id_turma), None)
    if not turma:
        print("Turma não encontrada ou você não está matriculado nela.\n")
        return

    questionarios = turma.get("questionarios", [])
    if not questionarios:
        print("Nenhum questionário disponível nesta turma.\n")
        return

    try:
        id_q = int(input("Digite o ID do questionário que deseja responder: "))
    except ValueError:
        print("ID inválido.")
        return

    q = next((qq for qq in questionarios if qq["id"] == id_q), None)
    if not q:
        print("Questionário não encontrado.\n")
        return

    # Verifica se já respondeu
    nota_existente = next((n for n in q.get("notas", []) if n["aluno_id"] == usuario["id"]), None)
    if nota_existente:
        print(f"Você já respondeu este questionário. Nota: {nota_existente['nota']}\n")
        return

    print(f"\nRespondendo: {q['titulo']}\n")
    total = len(q.get("perguntas", []))
    if total == 0:
        print("Questionário sem perguntas. Contate o professor.\n")
        return

    corretas = 0
    for idx, per in enumerate(q.get("perguntas", []), start=1):
        print(f"Q{idx}: {per['texto']}")
        alternativas = per.get("alternativas", [])
        letras = []
        for i, alt in enumerate(alternativas):
            letra = chr(ord('a') + i)
            letras.append(letra)
            print(f"  {letra}) {alt}")
        resposta = input("Sua resposta (letra): ").strip().lower()
        while resposta not in letras:
            print("Resposta inválida. Use a letra correspondente à alternativa.")
            resposta = input("Sua resposta (letra): ").strip().lower()
        resposta_index = ord(resposta) - ord('a')
        if resposta_index == per.get("correta_index"):
            corretas += 1

    # Calcula nota em escala 0-10
    nota = round((corretas / total) * 10, 2)
    q.setdefault("notas", []).append({"aluno_id": usuario["id"], "nota": nota})
    save_data(data)
    print(f"\nQuestionário finalizado. Você acertou {corretas}/{total} questões. Nota: {nota}\n")

def ver_notas_aluno(usuario, data):
    # Mostra notas do aluno por turma, por questionário, e média por turma
    turmas = [t for t in data["turmas"] if usuario["id"] in t.get("alunos", [])]
    if not turmas:
        print("Você não está matriculado em nenhuma turma.\n")
        return

    print("\n=== Minhas Notas ===")
    for t in turmas:
        print(f"\nTurma: {t['nome']}")
        questionarios = t.get("questionarios", [])
        if not questionarios:
            print("  Nenhum questionário cadastrado nesta turma.")
            continue

        notas_encontradas = []
        for q in questionarios:
            nota_obj = next((n for n in q.get("notas", []) if n["aluno_id"] == usuario["id"]), None)
            nota_str = f"{nota_obj['nota']}" if nota_obj else "Sem nota"
            print(f"  - Q{q['id']}: {q['titulo']} -> {nota_str}")
            if nota_obj:
                notas_encontradas.append(nota_obj['nota'])

        if notas_encontradas:
            media = sum(notas_encontradas) / len(notas_encontradas)
            print(f"  Média na turma: {media:.2f}")
        else:
            print("  Ainda não há notas lançadas para você nesta turma.")

# ---------- Área do Professor ----------
def area_professor(usuario, data):
    while True:
        print("\n=== Área do Professor ===")
        print("1. Visualizar turmas")
        print("2. Gerenciar turmas")
        print("3. Relatórios")
        print("0. Sair")
        opcao = input("Escolha: ")

        if opcao == '1':
            listar_turma_professor(usuario, data)
        elif opcao == '2':
            gerenciar_turmas(usuario, data)
        elif opcao == '3':
            relatorio_turma(data, usuario)
        elif opcao == '0':
            print('')
            break
        else:
            print("Opção inválida!\n")

# ---------- Funções de Turmas ----------
def criar_turma(professor, data):
    print("\n=== Criar Turma ===")
    nome_turma = input("Nome da turma: ").strip()
    novo_id = max([t.get("id", 0) for t in data["turmas"]], default=0) + 1

    turma = {
        "id": novo_id,
        "nome": nome_turma,
        "professor": professor["id"],
        "alunos": [],
        "conteudos": [],
        # usamos key 'questionarios' para os quizzes
        "questionarios": []
    }

    data["turmas"].append(turma)
    save_data(data)
    print(f"Turma '{nome_turma}' criada com sucesso!\n")

def listar_turma_professor(professor, data):
    turmas_professor = [t for t in data["turmas"] if t["professor"] == professor["id"]]
    if not turmas_professor:
        print("Você ainda não possui turmas.\n")
        return

    print("\n=== Suas Turmas ===")
    for t in turmas_professor:
        qcount = len(t.get("questionarios", []))
        print(f"ID: {t['id']} | Nome: {t['nome']} | Alunos: {len(t['alunos'])} | Questionários: {qcount}")

def gerenciar_turmas(professor, data):
    while True:
        print("\n=== Gerenciar Turmas ===")
        print("1. Criar nova turma")
        print("2. Adicionar conteúdo à turma")
        print("3. Adicionar alunos à turma")
        print("4. Ver alunos da turma")
        print("5. Criar questionário")
        print("6. Excluir turma")
        print("0. Voltar")
        opcao = input("Escolha: ")

        if opcao == '1':
            criar_turma(professor, data)
        elif opcao == '2':
            adicionar_conteudo_turma(data, professor)
        elif opcao == '3':
            adicionar_alunos_a_turma(data, professor)
        elif opcao == '4':
            ver_alunos_turma(data, professor)
        elif opcao == '5':
            criar_questionario_turma(data, professor)
        elif opcao == '6':
            excluir_turma(data, professor)
        elif opcao == '0':
            break
        else:
            print("Opção inválida!\n")

# ---------- Conteúdos ----------
def adicionar_conteudo_turma(data, professor):
    turmas_professor = [t for t in data["turmas"] if t["professor"] == professor["id"]]
    if not turmas_professor:
        print("Você não possui turmas para adicionar conteúdo.\n")
        return

    print("\n=== Suas Turmas ===")
    for t in turmas_professor:
        print(f"{t['id']} - {t['nome']}")

    try:
        id_turma = int(input("Digite o ID da turma para adicionar conteúdo: "))
        turma = next((t for t in turmas_professor if t["id"] == id_turma), None)
    except ValueError:
        print("ID inválido.")
        return

    if not turma:
        print("Turma não encontrada.\n")
        return

    titulo = input("Título do conteúdo: ").strip()

    print("\nDigite o conteúdo da aula (você pode colar várias linhas).")
    print("Quando terminar, digite 'FIM' em uma nova linha e pressione Enter.\n")

    linhas = []
    while True:
        linha = input()
        if linha.strip().upper() == "FIM":
            break
        linhas.append(linha)

    conteudo_texto = "\n".join(linhas)

    conteudo = {
        "id": len(turma.get("conteudos", [])) + 1,
        "titulo": titulo,
        "texto": conteudo_texto,
        "tipo": "texto",
        "data": datetime.now().strftime("%d/%m/%Y %H:%M")
    }

    turma.setdefault("conteudos", []).append(conteudo)
    save_data(data)
    print(f"\n✅ Conteúdo '{titulo}' adicionado à turma '{turma['nome']}' com sucesso!\n")


# ---------- Alunos ----------
def adicionar_alunos_a_turma(data, professor):
    turmas_professor = [t for t in data["turmas"] if t["professor"] == professor["id"]]
    if not turmas_professor:
        print("Você não possui turmas.\n")
        return

    print("\n=== Suas Turmas ===")
    for t in turmas_professor:
        print(f"{t['id']} - {t['nome']} | Alunos: {len(t['alunos'])}")

    try:
        id_turma = int(input("Digite o ID da turma: "))
        turma = next((t for t in turmas_professor if t["id"] == id_turma), None)
    except ValueError:
        print("ID inválido.")
        return

    if not turma:
        print("Turma não encontrada.")
        return

    alunos_disponiveis = [a for a in data["usuarios"] if a["tipo"] == "aluno" and id_turma not in a.get("turmas", [])]
    if not alunos_disponiveis:
        print("Todos os alunos já estão matriculados nesta turma.\n")
        return

    print("\n=== Alunos Disponíveis ===")
    for a in alunos_disponiveis:
        print(f"{a['id']} - {a['nome']}")

    ids_input = input("\nDigite os IDs dos alunos separados por vírgula para matricular: ")
    ids_list = [int(i.strip()) for i in ids_input.split(",") if i.strip().isdigit()]

    for aluno_id in ids_list:
        aluno = get_usuario_por_id(data, aluno_id)
        if aluno and id_turma not in aluno["turmas"]:
            aluno.setdefault("turmas", []).append(id_turma)
            turma.setdefault("alunos", []).append(aluno_id)

    save_data(data)
    print("Aluno(s) matriculado(s) com sucesso!\n")

def ver_alunos_turma(data, professor):
    turmas_professor = [t for t in data["turmas"] if t["professor"] == professor["id"]]
    if not turmas_professor:
        print("Você não possui turmas.\n")
        return

    print("\n=== Suas Turmas ===")
    for t in turmas_professor:
        print(f"{t['id']} - {t['nome']} ({len(t['alunos'])} alunos)")

    try:
        id_turma = int(input("Digite o ID da turma para visualizar alunos: "))
        turma = next((t for t in turmas_professor if t["id"] == id_turma), None)
    except ValueError:
        print("ID inválido.")
        return

    if not turma:
        print("Turma não encontrada.\n")
        return

    if not turma.get("alunos"):
        print("Nenhum aluno matriculado nesta turma.\n")
        return

    print(f"\n=== Alunos da Turma '{turma['nome']}' ===")
    for aluno_id in turma["alunos"]:
        aluno = get_usuario_por_id(data, aluno_id)
        if aluno:
            print(f"- {aluno['nome']} | Email: {aluno['email']} | Idade: {aluno['idade']}")

# ---------- Questionários (substitutos das atividades) ----------
def criar_questionario_turma(data, professor):
    turmas_professor = [t for t in data["turmas"] if t["professor"] == professor["id"]]
    if not turmas_professor:
        print("Você não possui turmas.\n")
        return

    print("\n=== Suas Turmas ===")
    for t in turmas_professor:
        print(f"{t['id']} - {t['nome']}")

    try:
        id_turma = int(input("Digite o ID da turma para criar questionário: "))
        turma = next((t for t in turmas_professor if t["id"] == id_turma), None)
    except ValueError:
        print("ID inválido.")
        return

    if not turma:
        print("Turma não encontrada.\n")
        return

    titulo = input("Título do questionário: ").strip()
    novo_id = max([q.get("id", 0) for q in turma.get("questionarios", [])], default=0) + 1

    perguntas = []
    print("\nAgora vamos adicionar perguntas ao questionário.")
    print("Ao finalizar, digite 'fim' como texto da pergunta.")

    q_count = 0
    while True:
        texto = input(f"\nPergunta {q_count+1} - Texto (ou 'fim' para terminar): ").strip()
        if texto.lower() == 'fim':
            break
        if not texto:
            print("Texto vazio. Tente novamente.")
            continue

        # pede número de alternativas (mínimo 2)
        while True:
            try:
                n_alt = int(input("Número de alternativas (min 2, max 6): "))
                if 2 <= n_alt <= 6:
                    break
            except ValueError:
                pass
            print("Número inválido. Informe um inteiro entre 2 e 6.")

        alternativas = []
        for i in range(n_alt):
            alt = input(f"  Alternativa {i+1}: ").strip()
            alternativas.append(alt if alt else " ")

        # pede índice da alternativa correta
        while True:
            try:
                for i, alt in enumerate(alternativas):
                    print(f"  {i}) {alt}")
                correta = int(input("Índice da alternativa correta (ex: 0): "))
                if 0 <= correta < len(alternativas):
                    break
            except ValueError:
                pass
            print("Índice inválido. Tente novamente.")

        perguntas.append({
            "texto": texto,
            "alternativas": alternativas,
            "correta_index": correta
        })
        q_count += 1

    questionario = {
        "id": novo_id,
        "titulo": titulo,
        "perguntas": perguntas,
        "notas": []  # lista de dicts: {"aluno_id": int, "nota": float}
    }

    turma.setdefault("questionarios", []).append(questionario)
    save_data(data)
    print(f"\nQuestionário '{titulo}' criado com {len(perguntas)} perguntas para a turma '{turma['nome']}'.")

# ---------- Notas & Relatórios ----------
def relatorio_turma(data, professor):
    turmas_professor = [t for t in data["turmas"] if t["professor"] == professor["id"]]
    if not turmas_professor:
        print("Você não possui turmas.\n")
        return

    print("\n=== Suas Turmas ===")
    for t in turmas_professor:
        print(f"{t['id']} - {t['nome']}")

    try:
        id_turma = int(input("Digite o ID da turma para gerar relatório: "))
    except ValueError:
        print("ID inválido.")
        return

    turma = next((t for t in turmas_professor if t["id"] == id_turma), None)
    if not turma:
        print("Turma não encontrada.\n")
        return

    alunos = turma.get("alunos", [])
    questionarios = turma.get("questionarios", [])

    if not alunos:
        print("Nenhum aluno matriculado nesta turma.\n")
        return

    print(f"\n=== Relatório da Turma: {turma['nome']} ===")
    # Cabeçalho de questionários
    if questionarios:
        print("Questionários:")
        for q in questionarios:
            print(f"  {q['id']} - {q['titulo']} (Perguntas: {len(q.get('perguntas', []))})")
    else:
        print("Nenhum questionário cadastrado.")

    soma_medias = 0
    count_medias = 0
    for aluno_id in alunos:
        aluno = get_usuario_por_id(data, aluno_id)
        if not aluno:
            continue
        notas_do_aluno = []
        print(f"\nAluno: {aluno['nome']} (ID: {aluno_id})")
        if questionarios:
            for q in questionarios:
                nota_obj = next((n for n in q.get("notas", []) if n["aluno_id"] == aluno_id), None)
                nota_str = f"{nota_obj['nota']}" if nota_obj else "Sem nota"
                print(f"  - Q{q['id']}: {q['titulo']} -> {nota_str}")
                if nota_obj:
                    notas_do_aluno.append(nota_obj['nota'])
        if notas_do_aluno:
            media_aluno = sum(notas_do_aluno) / len(notas_do_aluno)
            print(f"  Média do aluno: {media_aluno:.2f}")
            soma_medias += media_aluno
            count_medias += 1
        else:
            print("  Ainda não há notas para este aluno.")

    if count_medias:
        media_turma = soma_medias / count_medias
        print(f"\nMédia geral (entre alunos com notas): {media_turma:.2f}")
    else:
        print("\nNenhuma média calculável (ainda não há notas lançadas).")

# ---------- Excluir Turma ----------
def excluir_turma(data, professor):
    turmas_professor = [t for t in data["turmas"] if t["professor"] == professor["id"]]
    if not turmas_professor:
        print("Você não possui turmas para excluir.\n")
        return

    print("\n=== Suas Turmas ===")
    for t in turmas_professor:
        print(f"{t['id']} - {t['nome']}")

    try:
        id_turma = int(input("Digite o ID da turma para excluir: "))
        turma = next((t for t in turmas_professor if t["id"] == id_turma), None)
    except ValueError:
        print("ID inválido.")
        return

    if not turma:
        print("Turma não encontrada.\n")
        return

    confirmar = input(f"Tem certeza que deseja excluir a turma '{turma['nome']}'? (S/N): ").lower()
    if confirmar == 's':
        data["turmas"].remove(turma)
        for u in data["usuarios"]:
            if id_turma in u.get("turmas", []):
                u["turmas"].remove(id_turma)
        save_data(data)
        print(f"Turma '{turma['nome']}' excluída com sucesso!\n")
    else:
        print("Ação cancelada.\n")

# ---------- Main ----------
def main():
    data = load_data()
    # Compatibilidade: migrar 'atividades' para 'questionarios' caso existam turmas antigas
    migrated = False
    for t in data.get("turmas", []):
        if t.get("atividades") and not t.get("questionarios"):
            # converte atividades simples para questionarios vazios com notas
            questionarios = []
            for a in t.get("atividades", []):
                q = {
                    "id": a.get("id", 0),
                    "titulo": a.get("titulo", "Atividade migrada"),
                    "perguntas": [],  # não é possível recuperar perguntas automaticamente
                    "notas": a.get("notas", [])
                }
                questionarios.append(q)
            t["questionarios"] = questionarios
            migrated = True
    if migrated:
        save_data(data)

    while True:
        largura = 60  
        print("\n" + "="*largura)
        print("CLICK EDUCAÇÃO".center(largura))
        print("="*largura)
        print("1. Cadastrar Usuário")
        print("2. Fazer Login")
        print("0. Sair")
        print("="*largura)
        
        opcao = input("Escolha: ")

        if opcao == '1':
            cadastro_usuario(data)
        elif opcao == '2':
            login(data)
        elif opcao == '0':
            print("\nAté mais!\n")
            break
        else:
            print("Opção inválida!\n")

if __name__ == "__main__":
    main()
