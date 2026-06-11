import logging
import pandas as pd
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Loglama ayarları (Bulut panelinde hataları ve hareketleri görmek için)
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Senin BotFather'dan aldığın kesin Token
TOKEN = "8496498889:AAG-xVEYNVvdPqyLCIgHY _dZ2-0kl0rAWLU"

# CSV dosyasını okuyan fonksiyon
def verileri_yukle():
    try:
        return pd.read_csv('telefonlar.csv')
    except Exception as e:
        print(f"Hata: 'telefonlar.csv' dosyası okunamadı! {e}")
        return pd.DataFrame()

# 1. /start Komutu Verildiğinde İlk Menü (Markalar Listesi)
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    df = verileri_yukle()
    if df.empty:
        text = "❌ Veritabanı (telefonlar.csv) dosyası yüklenemedi veya bulunamadı!"
        if update.message: await update.message.reply_text(text)
        return

    text = (
        "🎮 **PUBG & Ağır Oyunlar FPS Botuna Xoş Gəldin!**\n\n"
        "📱 Telefonunun performansını öyrənmək üçün ilk öncə **Brend (Marka)** seçin:"
    )
    
    # CSV'deki benzersiz markaları çekip buton yapıyoruz
    markalar = df['Marka'].unique()
    keyboard = []
    row = []
    for idx, marka in enumerate(markalar):
        row.append(InlineKeyboardButton(marka, callback_data=f"brand_{marka}"))
        if len(row) == 2 or idx == len(markalar) - 1:  # Butonları yan yana ikişerli dizer
            keyboard.append(row)
            row = []
            
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.message:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode="Markdown")

# 2. Buton Tıklama Yönetimi (Marka -> Model -> Oyun -> Sonuç)
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    df = verileri_yukle()
    data = query.data

    # A) MARKA SEÇİLDİ -> MODELLERİ GETİR
    if data.startswith('brand_'):
        secilen_marka = data.split('_')[1]
        context.user_data['brand'] = secilen_marka
        
        modeller = df[df['Marka'] == secilen_marka]['Model'].unique()
        
        keyboard = []
        for model in modeller:
            keyboard.append([InlineKeyboardButton(model, callback_data=f"model_{model}")])
        keyboard.append([InlineKeyboardButton("⬅️ Geri (Markalar)", callback_data='ana_menyu')])
        
        await query.message.edit_text(f"📋 **{secilen_marka}** firmasına ait model seçin:", reply_markup=InlineKeyboardMarkup(keyboard))

    # B) MODEL SEÇİLDİ -> O MODELİN DESTEKLEDİĞİ AĞIR OYUNLARI GETİR
    elif data.startswith('model_'):
        secilen_model = data.split('_')[1]
        context.user_data['model'] = secilen_model
        secilen_marka = context.user_data.get('brand')
        
        oyunlar = df[(df['Marka'] == secilen_marka) & (df['Model'] == secilen_model)]['Oyun'].unique()
        
        keyboard = []
        for oyun in oyunlar:
            keyboard.append([InlineKeyboardButton(f"🎮 {oyun}", callback_data=f"game_{oyun}")])
        keyboard.append([InlineKeyboardButton("⬅️ Geri (Modeller)", callback_data=f"brand_{secilen_marka}")])
        
        await query.message.edit_text(f"🎯 **{secilen_model}** için test etmek istediğiniz ağır oyunu seçin:", reply_markup=InlineKeyboardMarkup(keyboard))

    # C) OYUN SEÇİLDİ -> MESAJI VE BİLGİLERİ EKLEME YANSIT
    elif data.startswith('game_'):
        secilen_oyun = data.split('_')[1]
        secilen_marka = context.user_data.get('brand')
        secilen_model = context.user_data.get('model')
        
        filtre = df[(df['Marka'] == secilen_marka) & (df['Model'] == secilen_model) & (df['Oyun'] == secilen_oyun)]
        
        if not filtre.empty:
            satir = filtre.iloc[0]
            text = (
                f"📱 **{satir['Marka']} {satir['Model']}**\n"
                f"🎮 Oyun: `{satir['Oyun']}`\n"
                f"⚙️ Ayar: **{satir['Grafik']} Grafika**\n\n"
                f"⚡ **FPS: {satir['FPS']} FPS oynatır**\n"
                f"📈 Sabitlik: {satir['Sabitlik']}\n"
                f"💾 RAM: {satir['RAM']}\n"
                f"🎛️ İşlemci: {satir['Islemci']}\n\n"
                f"📝 **Qeyd (Not):** {satir['Not']}"
            )
        else:
            text = "❌ Veri bulunamadı!"

        keyboard = [
            [InlineKeyboardButton("⬅️ Başka Oyun Seç", callback_data=f"model_{secilen_model}")],
            [InlineKeyboardButton("🏠 Ana Menyuya Dön", callback_data='ana_menyu')]
        ]
        await query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == 'ana_menyu':
        await start(update, context)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    
    print("Sistem hazır! Sınırsız bulut yayını için tetiklendi...")
    app.run_polling()

if __name__ == '__main__':
    main()
  
