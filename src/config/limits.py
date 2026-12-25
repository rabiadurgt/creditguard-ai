"""Karar kurallarında kullanılan, zamanla güncellenmesi gereken sınırlar."""

# Aylık net gelir sınırı (TL). 1 Ocak 2027'de geçerli olan net asgari ücrete
# (36.521,10 TL) göre yuvarlandı. Asgari ücret değişince burayı ve
# data/policies/policy_income.md içindeki tutarı birlikte güncelleyin.
MIN_MONTHLY_INCOME_TL = 36500

# Karar puanı REVIEW_FROM'un altındaysa olumlu, REJECT_FROM ve üstündeyse olumsuz
REVIEW_FROM = 0.10
REJECT_FROM = 0.25

# Taksit gelirin bu kadarını aşarsa sonuç, modelden bağımsız olarak olumsuzdur
MAX_PAYMENT_SHARE = 0.5

# Tüketici kredisinde en uzun vade: (en yüksek tutar TL, ay). 17.12.2026 tarihli ve
# 11620 sayılı BDDK kararı. Konut ve taşıt kredilerinin sınırları farklıdır.
TERM_LIMITS = [(250000, 36), (float("inf"), 24)]
