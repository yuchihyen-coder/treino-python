nome_produto = input("Nome do produto: ")

preco_unitario = float(input("Preço unitário: "))

quantidade = int(input("Quantidade: "))

subtotal = preco_unitario * quantidade

desconto = 0

if subtotal > 500:
    desconto = subtotal * 0.10

valor_final = subtotal - desconto

print("\n--- Resultado ---")

print(f"Produto: {nome_produto}")
print(f"Subtotal: R$ {subtotal:.2f}")
print(f"Desconto: R$ {desconto:.2f}")
print(f"Valor final: R$ {valor_final:.2f}")
