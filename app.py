import urllib.parse
import pandas as pd
import streamlit as st

# 2. CABEÇALHO COM LOGO À ESQUERDA E TÍTULO
col_logo, col_titulo = st.columns([1, 5])

with col_logo:
    # width= define o tamanho da logo
    st.image("logo.png", width=250)

with col_titulo:
    st.title("Sabor Paulista")


# 1. INICIALIZA A SACOLA/CARRINHO NA MEMÓRIA DA SESSÃO
if "carrinho" not in st.session_state:
    st.session_state.carrinho = []

# LINKS CSV EXPORTADOS DA PLANILHA DO GOOGLE (ABAS: BOLOS, CALDAS E BAIRROS)
URL_BOLOS_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQb3YXvzp4_Vi1DEexX6Gugozl4WLxik3bWtJuTS2wsbhTk_D3cgsbGr_nGTsXTA95fsYBmTaa_Xecj/pub?gid=0&single=true&output=csv"
URL_CALDAS_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQb3YXvzp4_Vi1DEexX6Gugozl4WLxik3bWtJuTS2wsbhTk_D3cgsbGr_nGTsXTA95fsYBmTaa_Xecj/pub?gid=1291588605&single=true&output=csv"
URL_BAIRROS_CSV = "https://docs.google.com/spreadsheets/d/e/2PACX-1vQb3YXvzp4_Vi1DEexX6Gugozl4WLxik3bWtJuTS2wsbhTk_D3cgsbGr_nGTsXTA95fsYBmTaa_Xecj/pub?gid=1025588921&single=true&output=csv"

# INFORMAÇÕES FIXAS DA VENDEDORA
NUMERO_VENDEDORA = "5511974286547"  # Insira o número real com DDD
CHAVE_PIX = "(11)974286547 (CELULAR) - Gabriele Gonçalves Generoso > Mercado Pago"
ENDERECO_RETIRADA = (
    "SQ 19 QUADRA 10 LOTE 50 - CENTRO > CIDADE OCIDENTAL (Descendo a rua do posto de gasolina)"
)


# FUNÇÕES DE LEITURA DAS PLANILHAS
@st.cache_data(ttl=60)
def carregar_dados_planilha(url, col_nome, col_valor):
    try:
        df = pd.read_csv(url)
        df.columns = df.columns.str.strip().str.upper()
        df["STATUS"] = df["STATUS"].astype(str).str.strip().str.upper()

        df_disponivel = df[df["STATUS"] == "DISPONIVEL"].copy()
        df_disponivel[col_valor] = (
            df_disponivel[col_valor]
            .astype(str)
            .str.replace(",", ".")
            .astype(float)
        )

        return dict(
            zip(df_disponivel[col_nome], df_disponivel[col_valor])
        )
    except Exception:
        return {}


@st.cache_data(ttl=60)
def carregar_caldas_gratuitas(url):
    try:
        df = pd.read_csv(url)
        df.columns = df.columns.str.strip().str.upper()
        df["STATUS"] = df["STATUS"].astype(str).str.strip().str.upper()

        df_disponivel = df[df["STATUS"] == "DISPONIVEL"]
        return df_disponivel["SABOR"].tolist()
    except Exception:
        return []


# CARREGAMENTO DOS DADOS (SEM CONFIGURAÇÃO)
dict_bolos = carregar_dados_planilha(URL_BOLOS_CSV, "SABOR", "PRECO")
lista_caldas = carregar_caldas_gratuitas(URL_CALDAS_CSV)
dict_bairros = carregar_dados_planilha(URL_BAIRROS_CSV, "BAIRRO", "VALOR")

# CABEÇALHO DO APP
st.header("FAÇA SEU PEDIDO 🍰")
st.info(f"🔑 **CHAVE PIX:** {CHAVE_PIX}")

# --- SEÇÃO 1: MONTAGEM E ADIÇÃO DE PRODUTOS ---
st.subheader("1. Escolha seus bolos e caldas")

if dict_bolos and lista_caldas:
    col_bolo, col_calda, col_qtd = st.columns([2, 2, 1])

    with col_bolo:
        sabor_sel = st.selectbox(
            "Sabor do Bolo:",
            options=list(dict_bolos.keys()),
            format_func=lambda x: f"{x} (R$ {dict_bolos[x]:.2f})".replace(
                ".", ","
            ),
        )

    with col_calda:
        # A calda é escolhida obrigatoriamente para cada unidade de bolo do lote
        calda_sel = st.selectbox("Calda para este bolo:", options=lista_caldas)

    with col_qtd:
        qtd_sel = st.number_input(
            "Qtd:", min_value=1, max_value=10, value=1, step=1
        )

    if st.button("➕ Adicionar à Sacola"):
        preco_unitario = float(dict_bolos.get(sabor_sel, 0.0))
        item = {
            "sabor": sabor_sel,
            "calda": calda_sel,
            "quantidade": qtd_sel,
            "preco_unitario": preco_unitario,
            "subtotal": preco_unitario * qtd_sel,
        }
        st.session_state.carrinho.append(item)
        st.toast(
            f"{qtd_sel}x {sabor_sel} com calda de {calda_sel} adicionado à sacola! 🎉"
        )
else:
    st.error(
        "Erro ao carregar cardápio da planilha. Verifique a disponibilidade dos produtos."
    )

# --- SEÇÃO 2: RESUMO DA SACOLA ---
st.markdown("---")
st.subheader("🛍️ Sua Sacola de Pedidos")

total_bolos = 0.0

if len(st.session_state.carrinho) == 0:
    st.caption(
        "Sua sacola está vazia. Escolha um bolo e calda acima para começar!"
    )
else:
    for idx, item in enumerate(st.session_state.carrinho):
        col_txt, col_btn = st.columns([4, 1])
        with col_txt:
            st.write(
                f"**{item['quantidade']}x {item['sabor']}** (Calda: {item['calda']}) — **R$ {item['subtotal']:.2f}**".replace(
                    ".", ","
                )
            )
        with col_btn:
            if st.button("❌", key=f"del_{idx}"):
                st.session_state.carrinho.pop(idx)
                st.rerun()

        total_bolos += item["subtotal"]

# --- SEÇÃO 3: FORMA DE RECEBIMENTO E PAGAMENTO ---
st.markdown("---")
st.subheader("2. Forma de Pagamento")

entrega = st.radio(
    "Como deseja receber seu pedido?", ["Retirada no local", "Entrega"]
)

bairro_selecionado = ""
rua_numero = ""
ponto_referencia = ""
valor_frete = 0.0

if entrega == "Entrega":
    if dict_bairros:
        bairro_selecionado = st.selectbox(
            "Selecione seu Bairro:",
            options=list(dict_bairros.keys()),
            format_func=lambda x: f"{x} - Taxa: R$ {dict_bairros[x]:.2f}".replace(
                ".", ","
            ),
        )
        valor_frete = float(dict_bairros.get(bairro_selecionado, 0.0))

    rua_numero = st.text_input("Rua e Número da Residência:", key="input_rua")
    ponto_referencia = st.text_input(
        "Ponto de Referência (Opcional):", key="input_ref"
    )

    # ALERTA VISUAL DE LOCALIZAÇÃO DO GPS
    st.warning(
        "📍 **Aviso Importante para Entrega:**\n\n"
        "Após clicar no botão de enviar para o WhatsApp, lembre-se de enviar a sua **Localização Atual/Fixada** (no ícone de clipe 📎 da conversa) para ajudar o entregador!"
    )

else:
    st.info(f"📍 **Endereço para retirada:** {ENDERECO_RETIRADA}")

pagamento = st.selectbox(
    "Forma de pagamento:", ["PIX", "Cartão", "Dinheiro"]
)

# TOTAL GERAL E BOTÃO DE FINALIZAR
valor_total_final = total_bolos + valor_frete
st.subheader(
    f"💰 **Total Geral:** R$ {valor_total_final:.2f}".replace(".", ",")
)

btn_enviar = st.button("Gerar Pedido 📲")

# --- PROCESSAMENTO E ENVIO PARA O WHATSAPP ---
if btn_enviar:
    if len(st.session_state.carrinho) == 0:
        st.error(
            "Sua sacola está vazia! Adicione pelo menos um bolo para continuar."
        )
    elif entrega == "Entrega" and not rua_numero.strip():
        st.error(
            "Por favor, informe a Rua e o Número da sua residência para a entrega!"
        )
    else:
        # Endereço formatado
        if entrega == "Entrega":
            texto_endereco = f"{rua_numero.strip()} - Bairro: {bairro_selecionado}"
            if ponto_referencia.strip():
                texto_endereco += f" (Ref: {ponto_referencia.strip()})"
        else:
            texto_endereco = f"Retirada no local ({ENDERECO_RETIRADA})"

        # Montagem do resumo detalhado de produtos + caldas
        resumo_itens = ""
        for it in st.session_state.carrinho:
            resumo_itens += f"• {it['quantidade']}x {it['sabor']} | Calda: {it['calda']} - R$ {it['subtotal']:.2f}\n".replace(
                ".", ","
            )

        # Formatação final da mensagem
        mensagem = (
            f"🚨 *NOVO PEDIDO DE BOLO* 🚨\n\n"
            f"📋 *ITENS DO PEDIDO:*\n{resumo_itens}\n"
            f"🛵 *Frete:* R$ {valor_frete:.2f}\n"
            f"💰 *TOTAL FINAL:* R$ {valor_total_final:.2f}\n\n"
            f"📦 *Modalidade:* {entrega}\n"
            f"📍 *Endereço:* {texto_endereco}\n"
            f"💳 *Pagamento:* {pagamento}\n"
        ).replace(".", ",")

        if pagamento == "PIX":
            mensagem += f"🔑 *Chave PIX:* {CHAVE_PIX}\n"

        if entrega == "Entrega":
            mensagem += "\n📍 *Por favor, envie sua localização atual aqui no WhatsApp logo em seguida para agilizar a entrega!*"

        mensagem_codificada = urllib.parse.quote(mensagem)
        link_whatsapp = f"https://api.whatsapp.com/send?phone={NUMERO_VENDEDORA}&text={mensagem_codificada}"

        st.success("Pedido gerado com sucesso!")
        st.link_button("📲 Enviar Pedido pelo WhatsApp", link_whatsapp)