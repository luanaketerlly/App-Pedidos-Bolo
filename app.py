import urllib.parse
import streamlit as st

# Configuração visual da página no celular
st.set_page_config(page_title="Faça seu Pedido 🍰", layout="centered")

st.title("Faça seu Pedido 🍰")
st.write("Monte seu bolo e envie o pedido diretamente para o nosso WhatsApp!")

# 1. Formulário de Pedido
with st.form("form_pedido"):
    # Escolha do Sabor
    sabor = st.selectbox(
        "Escolha o sabor do bolo:",
        ["Cenoura", "Chocolate", "Fubá com Goiabada", "Red Velvet"],
    )

    # Escolha da Calda
    calda = st.selectbox(
        "Escolha a calda:",
        ["Chocolate Brigadeiro", "Ninho", "Beijinho", "Sem Calda"],
    )

    # Tipo de Entrega
    entrega = st.radio(
        "Forma de recebimento:",
        ["Retirada no local", "Entrega"],
    )

    # Campo condicional/opcional de endereço
    endereco = ""
    if entrega == "Entrega":
        endereco = st.text_input(
            "Endereço completo para entrega:",
            placeholder="Rua, Número, Bairro e Ponto de Referência",
        )

    # Forma de Pagamento
    pagamento = st.selectbox(
        "Forma de pagamento:",
        ["PIX", "Cartão na entrega", "Dinheiro"],
    )

    # Botão de envio do formulário
    submitted = st.form_submit_button("Gerar Pedido 📲")

# 2. Lógica de Envio do Pedido
if submitted:
    if entrega == "Entrega" and not endereco.strip():
        st.error("Por favor, preencha o endereço para entrega!")
    else:
        numero_vendedora = "5561999999999"  # Coloque o número com DDD aqui

        texto_endereco = (
            endereco if entrega == "Entrega" else "Cliente vai retirar no local"
        )

        mensagem = (
            f"🚨 *NOVO PEDIDO DE BOLO* 🚨\n\n"
            f"🎂 *Bolo:* {sabor}\n"
            f"🍫 *Calda:* {calda}\n"
            f"🛵 *Tipo:* {entrega}\n"
            f"📍 *Endereço:* {texto_endereco}\n"
            f"💳 *Pagamento:* {pagamento}\n\n"
            f"Aguardando confirmação do pedido!"
        )

        # Prepara a URL para o WhatsApp
        mensagem_codificada = urllib.parse.quote(mensagem)
        link_whatsapp = f"https://api.whatsapp.com/send?phone={numero_vendedora}&text={mensagem_codificada}"

        st.success("Pedido pronto! Clique no botão abaixo para enviar:")

        # Botão que redireciona para o WhatsApp
        st.link_button("📲 Enviar Pedido pelo WhatsApp", link_whatsapp)