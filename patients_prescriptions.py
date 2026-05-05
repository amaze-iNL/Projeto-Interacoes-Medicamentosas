from typing import Optional

import random
import json
import os
import numpy as np
import pandas as pd

# Read medications from text file1

script_folder: str = os.path.dirname(os.path.abspath(__file__))
file_path: str = os.path.join(script_folder, "tabelo.txt")

with open(file_path, "r", encoding="utf-8") as file:
    medications: list[str] = [line.strip() for line in file if line.strip()]

legend: dict[int, str] = {
    1: "No clinical significance",
    2: "Potentially severe",
    3: "Enhancer of therapeutic/toxic effect of drugs in the horizontal column",
    4: "Enhancer of therapeutic/toxic effect of drugs in the vertical column",
    5: "Reducer of therapeutic/toxic effect of drugs in the horizontal column",
    6: "Reducer of therapeutic/toxic effect of drugs in the vertical column",
}

matrix: Optional[np.ndarray] = None

"""
Variável global para guardar os pacientes e a as suas receitas
"""
global_patients = []



def generate_patients(n_clientes: int = 5):
    """
    Gera uma lista de utentes com IDs, nomes e receitas médicas aleatórias.
    """
    nomes = ["Manel", "Tobias", "Pedro", "Xavier", "Paulo"]
    patients = []

    for i in range(1, n_clientes + 1):
        quantidade_meds = random.randint(2, 5)
        receita = random.sample(medications, quantidade_meds)

        patients.append({
            "id": i,
            "nome": random.choice(nomes),
            "receita": receita,
        })
    print("Patients have been successfully registered")
    return patients



def show_patients(patients_list):
    """
    Exibe os pacientes registados no sistema.
    """
    if not patients_list:
        print("\nAttention! No patients found. Generate them first (Option 8).\n")
        return

    print("\n ---PATIENTS LIST--- \n")
    for p in patients_list:
        print(p)


def generate_matrix() -> None:
    """
    Gera uma matriz NumPy preenchida com valores aleatórios de 1 a 6.
    """
    global matrix
    n: int = len(medications)
    matrix = np.random.randint(1, 7, size=(n, n))  # values 1..6
    np.fill_diagonal(matrix, 1)  # No clinical significance on diagonal
    print("\n Matrix generated successfully!\n")


def show_matrix() -> None:
    """
    Exibe a matriz de interações atual de forma legível no terminal.
    """
    if matrix is None:
        print("\n️ Please generate the matrix first!\n")
        return
    print("\nDrug Interaction Matrix (1..6):\n")
    print(matrix)


def check_interaction() -> None:
    """
    Permite consultar a interação detalhada entre dois fármacos pelos índices.
    """
    if matrix is None:
        print("\n Please generate the matrix first!\n")
        return

    print("\nList of Medications:\n")
    for i, med in enumerate(medications):
        print(f"{i} - {med}")

    try:
        i: int = int(input("\nIndex of 1st medication: "))
        j: int = int(input("Index of 2nd medication: "))

        if 0 <= i < len(medications) and 0 <= j < len(medications):
            # matrix is not None here due to earlier check
            val: int = int(matrix[i][j])  # type: ignore[index]
            print("\nInteraction between:")
            print(f"{medications[i]}  X  {medications[j]}")
            print(f"Value: {val}")
            print(f"Meaning: {legend[val]}\n")
        else:
            print("\n Invalid indices!\n")

    except ValueError:
        print("\n Please enter numbers only!\n")


def export_txt() -> None:
    """Exporta a matrix para um ficheiro txt"""
    import os

    if matrix is None:
        print("\n Please generate the matrix first!\n")
        return

    filename: str = input("TXT file name (ex: matrix.txt): ").strip()

    if not filename:
        filename = "matrix"

    if not filename.lower().endswith(".txt"):
        filename += ".txt"

    script_folder: str = os.path.dirname(os.path.abspath(__file__))
    path: str = os.path.join(script_folder, filename)

    df: pd.DataFrame = pd.DataFrame(matrix, index=medications, columns=medications)

    with open(path, "w", encoding="utf-8") as f:
        f.write("DRUG INTERACTION MATRIX (1..6)\n\n")
        f.write(df.to_string())
        f.write("\n\nLEGEND:\n")
        for k in sorted(legend):
            f.write(f"{k} - {legend[k]}\n")

    print(f"\n TXT saved at:\n{path}\n")


def export_excel() -> None:
    """Exporta a matrix para um ficheiro excel"""
    if matrix is None:
        print("\n Please generate the matrix first!\n")
        return

    filename: str = input("Excel file name (ex: matrix.xlsx): ").strip()
    if not filename:
        filename = "matrix.xlsx"
    if not filename.lower().endswith(".xlsx"):
        filename += ".xlsx"

    df: pd.DataFrame = pd.DataFrame(matrix, index=medications, columns=medications)
    legend_df: pd.DataFrame = pd.DataFrame(
        [{"Value": k, "Meaning": legend[k]} for k in legend]
    )

    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Matrix")
        legend_df.to_excel(writer, sheet_name="Legend", index=False)

    print(f"\n Excel saved as: {filename}\n")


def show_legend() -> None:
    """Mostra a descrição detalhada para cada indice de significância
    """
    print("\nLegend (1..6):\n")
    for k in sorted(legend.keys()):
        print(f"{k} - {legend[k]}")
    print("")


def calculate_all_balances() -> None:
    """
    Calcula o balanço de interações para cada paciente.
    Usa uma função lambda para mapear os nomes de medicamentos para índices.
    """
    global global_patients
    if matrix is None or not global_patients:
        print("\nAttention: Please generate Matrix or Patients before calculation!\n")
        return

    # Função anónima para obter o índice de um medicamento na lista global
    get_idx = lambda med_name: medications.index(med_name)

    for p in global_patients:
        # Usamos map mais lambda para converter a lista de nomes em lista de índices
        indices = list(map(get_idx, p["receita"]))

        # O balanço total (B) é a soma das interações entre todos os pares (i, j)
        # B = Σ Matrix[i][j]
        total_balanco = 0
        for i in range(len(indices)):
            for j in range(i + 1, len(indices)):
                total_balanco += int(matrix[indices[i]][indices[j]])

        # Guardamos o balanço no dicionário do paciente
        p["balanco_interacoes"] = total_balanco

    print("\nInteraction balances calculated successfully!\n")


def export_patients_json() -> None:
    """Guarda todas as receitas e balanços num ficheiro JSON."""
    if not global_patients:
        print("\n[!] No patients to export!\n")
        return

    filename = "prescricoes_final.json"
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(global_patients, file, indent=4, ensure_ascii=False)

    print(f"\n[SUCCESS] File '{filename}' generated!\n")

def export_meds_csv():
    """Exporta a lista de medicamentos para CSV.."""
    import csv
    with open('medicamentos.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Nome do Medicamento"])
        for i, med in enumerate(medications):
            writer.writerow([i, med])
    print("\nCSV file of meds generated successfully!\n")


def menu() -> None:
    """
    Menu de interação com o utilizador
    """
    global global_patients

    while True:
        print("====== DRUG INTERACTION SYSTEM ======")
        print("1 - Generate Random Matrix")
        print("2 - Show Matrix")
        print("3 - Check Interaction")
        print("4 - Show Legend")
        print("5 - Export to TXT")
        print("6 - Export to Excel (.xlsx)")
        print("7 - Exit")
        print("8 - Generate Patients")
        print("9 - Show Patients")
        print("10 - Calculate All Balances")
        print("11 - Export Patients to JSON")
        print("12 - Export Medications to CSV")

        option: str = input("\nChoose an option: ").strip()

        if option == "1":
            generate_matrix()
        elif option == "2":
            show_matrix()
        elif option == "3":
            check_interaction()
        elif option == "4":
            show_legend()
        elif option == "5":
            export_txt()
        elif option == "6":
            export_excel()
        elif option == "7":
            print("\nClosing system...")
            break
        elif option == "8":
            global_patients = generate_patients(10)
        elif option == "9":
            show_patients(global_patients)
        elif option == "10":
            calculate_all_balances()
        elif option == "11":
            export_patients_json()
        elif option == "12":
            export_meds_csv()
        else:
            print("\n Invalid option!\n")


menu()