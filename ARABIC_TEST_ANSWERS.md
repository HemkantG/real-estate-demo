# Arabic Answer Cheat Sheet for Testing

Copy-paste the Arabic answers below when the bot asks each question.
Multiple options are provided for each — pick any ONE.

---

## Q1 — "First off, what's your name?"

| Arabic Answer | Meaning |
|---|---|
| `اسمي أحمد` | My name is Ahmed |
| `أنا محمد` | I am Mohammed |
| `اسمي سارة` | My name is Sarah |

---

## Q2 — "Who all will be living in this new home? Just yourself, or with family?"

| Arabic Answer | Meaning | Extracts |
|---|---|---|
| `مع عائلتي` | With my family | family |
| `مع زوجتي وأطفال` | With my wife and kids | wife/partner + children |
| `بمفردي` | By myself (alone) | solo |
| `أنا وزوجي` | Me and my husband | husband |
| `مع والدتي` | With my mother | parents |

---

## Q3 — "Are you buying this to live in yourself, or more as an investment?"

| Arabic Answer | Meaning | Extracts |
|---|---|---|
| `للسكن` | For living | self_use |
| `للسكن الشخصي` | For personal living | self_use |
| `استثمار` | Investment | investment |
| `عائلتي تحتاج منزل جديد` | My family needs a new home | self_use |

---

## Q4 — "What budget range works for you? A rough range in AED is perfect."

| Arabic Answer | Meaning | Extracts |
|---|---|---|
| `٢ مليون` | 2 million | AED 2M (budget_min: 2000) |
| `1 مليون إلى 2 مليون` | 1 to 2 million | AED 1M–2M |
| `٥٠٠ ألف` | 500 thousand | AED 500K |
| `3 مليون درهم` | 3 million dirhams | AED 3M |
| `1.5 مليون` | 1.5 million | AED 1.5M |

---

## Q5 — "What size home are you thinking — studio, 1BR, 2BR, 3BR, or something bigger?"

| Arabic Answer | Meaning | Extracts |
|---|---|---|
| `غرفتين` | Two bedrooms | 2BR |
| `غرفتين نوم` | Two bedrooms (formal) | 2BR |
| `ثلاث غرف نوم` | Three bedrooms | 3BR |
| `غرفة نوم` | One bedroom | 1BR |
| `غرفه` | One room (Gulf spelling) | 1BR |
| `3 غرف` | 3 rooms | 3BR |
| `استوديو` | Studio | Studio |
| `أكبر` | Bigger (offered in question) | 3BR |
| `فيلا` | Villa | 4BR |
| `شقة` | Apartment | 1BR |
| `شقه` | Apartment (Gulf spelling) | 1BR |
| `كبير` | Big/Large | 3BR |
| `صغير` | Small | Studio |

---

## Q6 — "Do you have a preferred area in Dubai — Marina, Downtown, Palm Jumeirah — or open to suggestions?"

| Arabic Answer | Meaning | Extracts |
|---|---|---|
| `مارينا` | Marina | Dubai Marina |
| `مرسى دبي` | Dubai Marina (formal) | Dubai Marina |
| `النخلة` | The Palm | Palm Jumeirah |
| `نخلة جميرا` | Palm Jumeirah | Palm Jumeirah |
| `داون تاون` | Downtown | Downtown Dubai |
| `وسط دبي` | Downtown Dubai | Downtown Dubai |
| `الخليج التجاري` | Business Bay | Business Bay |
| `دبي هيلز` | Dubai Hills | Dubai Hills |
| `البرشاء` | Al Barsha | Al Barsha |

---

## Q7 — "What does a typical weekend look like for you? Any sports, hobbies, or activities you enjoy?"

| Arabic Answer | Meaning | Extracts |
|---|---|---|
| `سباحة وركض` | Swimming and running | sports: swimming, running |
| `يوغا وتأمل` | Yoga and meditation | sports: yoga + spiritual: meditation |
| `كرة القدم` | Football | sports: football |
| `مشي في الحديقة` | Walking in the garden | nature: walking, garden |
| `نادي رياضي وسباحة` | Gym and swimming | sports: gym, swimming |
| `أحب المسجد والمشي` | I like mosque and walking | spiritual: mosque + nature: walking |

---

## Q8 — "Last one — when are you looking to move? Immediately, within 6 months, a year, or just exploring for now?"

| Arabic Answer | Meaning | Extracts |
|---|---|---|
| `فوراً` | Immediately | immediate |
| `حالاً` | Right now | immediate |
| `خلال ٦ أشهر` | Within 6 months | 6_months |
| `سنة` | A year | 1_year |
| `أتصفح فقط` | Just browsing | exploring |
| `لا استعجال` | No rush | exploring |

---

## Example Full Conversation Flow

Use these answers in sequence for a complete test:

1. **Name:** `اسمي أحمد`
2. **Family:** `مع زوجتي وأطفال`
3. **Purpose:** `للسكن`
4. **Budget:** `1 مليون إلى 2 مليون`
5. **Property type:** `غرفتين نوم`
6. **Location:** `مارينا`
7. **Lifestyle:** `سباحة وركض`
8. **Timeline:** `خلال ٦ أشهر`

After answering all 8, the bot should transition to lifestyle analysis and present matching properties.
