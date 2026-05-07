# 💰 AI-Driven Personal Finance Tracker

Süni zəka ilə gücləndirilmiş şəxsi maliyyə idarəetmə sistemi. Xərclərinizi ağıllı şəkildə kateqoriyalara ayırın, maliyyə sağlamlığınızı analiz edin və fərdiləşdirilmiş tövsiyələr alın.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.45-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-Llama_3.3_70B-F55036?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

---

## ✨ Xüsusiyyətlər

### 🤖 Core Features
| Xüsusiyyət | Açıqlama |
|------------|----------|
| **Smart Categorization** | AI xərcləri avtomatik kateqoriyalara ayırır (məs: "Wolt 15 AZN" → Food & Dining) |
| **Spending Analytics** | Plotly ilə interaktiv pie chart və line chart dashboard |
| **AI Financial Advisor** | Xərcləmə pattern-lərini analiz edib Azərbaycan dilində tövsiyələr verir |
| **Budget Goal Setting** | Aylıq limit qoyun, AI limitə yaxınlaşdıqda xəbərdarlıq etsin |

### 🚀 Senior Features
| Xüsusiyyət | Açıqlama |
|------------|----------|
| **Anomaly Detection** | Şübhəli xərcləri və unudulmuş abunəlikləri aşkarlayır |
| **Forecasting** | Ayın sonunda nə qədər pulunuzun qalacağını təxmin edir |
| **Financial Health Score** | AI tərəfindən hesablanmış 0-100 maliyyə sağlamlığı balı |

### 🛡️ Technical
- **Pydantic** ilə data validasiyası
- **LLM Streaming** — real-vaxt düşünmə effekti
- **CSV/Excel** fayl yükləmə dəstəyi
- **Modulyar arxitektura** — `app.py` (UI) + `finance_engine.py` (məntiqi)

---

## 🏗️ Texnologiya Steki

| Texnologiya | Rol |
|-------------|-----|
| [Streamlit](https://streamlit.io/) | UI framework |
| [Pandas](https://pandas.pydata.org/) | Data emalı və analitika |
| [Plotly](https://plotly.com/) | İnteraktiv vizuallaşdırma |
| [LangChain](https://www.langchain.com/) + [Groq](https://groq.com/) | AI engine (Llama 3.3 70B) |
| [Pydantic](https://docs.pydantic.dev/) | Data validasiyası |

---

## 📦 Quraşdırma

### 1. Reponu klonlayın
```bash
git clone https://github.com/nihadidriszade1/Day10_AI_Finance_Tracker.git
cd ai-finance-tracker
```

### 2. Virtual mühit yaradın (tövsiyə olunur)
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Asılılıqları quraşdırın
```bash
pip install -r requirements.txt
```

### 4. Tətbiqi işə salın
```bash
streamlit run app.py
```

### 5. API Key daxil edin
Tətbiq açıldıqdan sonra sidebar-da **Groq API Key** daxil edin.

> 🔑 Pulsuz API key əldə edin: [console.groq.com](https://console.groq.com)

---

## 📁 Layihə Strukturu

```
ai-finance-tracker/
├── app.py                 # Əsas Streamlit tətbiqi (UI)
├── finance_engine.py      # Maliyyə məntiqi, AI, analitika
├── requirements.txt       # Python asılılıqları
├── TECHNICAL_DOCS.md      # Texniki sənəd
├── LICENSE                # MIT Lisenziya
├── .gitignore             # Git ignore qaydaları
└── README.md              # Bu fayl
```

---

## 📸 Ekran Görüntüləri

### Dashboard
- 🥧 Kateqoriya üzrə xərclərin pie chart-ı
- 📈 Gündəlik xərcləmə trendi (line chart)
- 🎯 Büdcə progress barı
- 🏥 Maliyyə Sağlamlığı Balı

### AI Məsləhətçi
- 💬 Streaming formatında fərdiləşdirilmiş tövsiyələr
- 🔍 Anomaliya aşkarlanması
- 🔮 Ayın sonu proqnozu

---

## 📊 CSV/Excel Format

Fayl yükləmək üçün aşağıdakı sütun adlarından istifadə edin:

| Sütun | Tip | Nümunə |
|-------|-----|--------|
| `date` | Tarix | 2026-05-07 |
| `description` | Mətn | Wolt sifarişi |
| `amount` | Rəqəm | 15.50 |
| `category` | Mətn (opsional) | Food & Dining |

**Dəstəklənən kateqoriyalar:** Food & Dining, Groceries, Transportation, Entertainment, Shopping, Health & Fitness, Bills & Utilities, Education, Travel, Subscriptions, Personal Care, Home & Garden, Gifts & Donations, Business, Income, Other

---

## 🤝 Töhfə Vermək

1. Reponu fork edin
2. Feature branch yaradın (`git checkout -b feature/amazing-feature`)
3. Dəyişiklikləri commit edin (`git commit -m 'Add amazing feature'`)
4. Branch-ı push edin (`git push origin feature/amazing-feature`)
5. Pull Request açın

---

## 📄 Lisenziya

Bu layihə [MIT License](LICENSE) altında lisenziyalaşdırılıb.

---

## 👤 Müəllif

**Day 10 — 30 Day Challenge**

> *Süni zəka ilə maliyyə azadlığına doğru!* 🚀
