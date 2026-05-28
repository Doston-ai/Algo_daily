matn = "Sun'iy intellekt texnologiyalari 2025-yilda yanada keng rivojlandi. " \
"Hozirgi kunda dunyo bo‘yicha 1000 dan ortiq yirik kompaniyalar sun'iy intellektdan foydalanmoqda. " \
"Tadqiqotlarga ko‘ra, ishlab chiqarish samaradorligi o‘rtacha 25 foizga oshgan. Universitetlarda ham 50 dan ortiq fanlarda sun'iy intellekt texnologiyalaridan foydalanish yo‘lga qo‘yilgan." \
" Kelajakda ushbu ko‘rsatkichlar 2 yoki 3 barobar ortishi kutilmoqda."

# Masala: Matndagi barcha sonlarni aniqlash va ularning sonini hisoblash.
# Natija: 2025, 1000, 25, 50, 2, 3.

def find_numbers_in_text(text):
    numbers = []
    current_number = ""
    
    for char in text:
        if char.isdigit():
            current_number += char
        else:
            if current_number:
                numbers.append(int(current_number))
                current_number = ""
    
    # Check if there is a number at the end of the text
    if current_number:
        numbers.append(int(current_number))
    
    return numbers
numbers_in_text = find_numbers_in_text(matn)
print("Matndagi sonlar:", numbers_in_text)
