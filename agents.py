
AGENTS = {
    "research": {
        "name": "Research Agent",
        "role": "Melakukan riset dan analisis pasar",
        "status": "idle"
    },
    "product": {
        "name": "Product Agent",
        "role": "Menyusun konsep produk digital",
        "status": "idle"
    },
    "quality": {
        "name": "Quality Agent",
        "role": "Memeriksa kualitas produk",
        "status": "idle"
    },
    "marketing": {
        "name": "Marketing Agent",
        "role": "Menyusun strategi pemasaran",
        "status": "idle"
    },
    "finance": {
        "name": "Finance Agent",
        "role": "Mencatat dan menganalisis keuangan",
        "status": "idle"
    }
}

def get_all_agents():
    return AGENTS

