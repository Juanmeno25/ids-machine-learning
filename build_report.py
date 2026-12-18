"""Membuat laporan PDF dari results/summary.json dan figures/.
Pemakaian: python build_report.py --github https://github.com/USERNAME/REPO
"""
import json, argparse
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (CondPageBreak, BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image,
                                Table, TableStyle, PageBreak, NextPageTemplate, KeepTogether)
from reportlab.lib.utils import ImageReader

ap = argparse.ArgumentParser()
ap.add_argument("--github", default="[isi tautan repositori GitHub]")
ap.add_argument("--out", default="Laporan_IDS_Machine_Learning_Juan_103112430035.pdf")
args = ap.parse_args()

S = json.load(open("results/summary.json"))
R = pd.DataFrame(S["results"])
CR = S["classification_report"]

F = "Times-Roman"; FB = "Times-Bold"; FI = "Times-Italic"
body = ParagraphStyle("body", fontName=F, fontSize=12, leading=18, alignment=TA_JUSTIFY, spaceAfter=6)
h1 = ParagraphStyle("h1", fontName=FB, fontSize=14, leading=18, spaceBefore=10, spaceAfter=6, keepWithNext=1)
h2 = ParagraphStyle("h2", fontName=FB, fontSize=12, leading=16, spaceBefore=6, spaceAfter=4, keepWithNext=1)
cap = ParagraphStyle("cap", fontName=FB, fontSize=10.5, leading=13, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10)
capt = ParagraphStyle("capt", parent=cap, spaceBefore=8, spaceAfter=3)
bul = ParagraphStyle("bul", parent=body, leftIndent=18, bulletIndent=4, spaceAfter=3)
cell = ParagraphStyle("cell", fontName=F, fontSize=10, leading=12)
cellb = ParagraphStyle("cellb", parent=cell, fontName=FB)
cellc = ParagraphStyle("cellc", parent=cell, alignment=TA_CENTER)
cellcb = ParagraphStyle("cellcb", parent=cellc, fontName=FB)
code = ParagraphStyle("code", fontName="Courier", fontSize=9, leading=11, alignment=0, spaceAfter=6, leftIndent=10)
ref = ParagraphStyle("ref", parent=body, leftIndent=28, firstLineIndent=-28, spaceAfter=6)
ctitle = ParagraphStyle("ct", fontName=FB, fontSize=16, leading=21, alignment=TA_CENTER)
ccenter = ParagraphStyle("cc", fontName=F, fontSize=12, leading=18, alignment=TA_CENTER)
ccenterb = ParagraphStyle("ccb", parent=ccenter, fontName=FB)

def P(t, s=body): return Paragraph(t, s)
def B(t): return Paragraph(t, bul, bulletText="\u2022")
def d(x, n=2): return f"{x:.{n}f}".replace(".", ",")
def pct(x): return f"{x*100:.2f}".replace(".", ",") + "%"
def num(x): return f"{x:,}".replace(",", ".")
def fig(path, w=15.5):
    iw, ih = ImageReader(path).getSize()
    return Image(path, width=w*cm, height=w*cm*ih/iw)
def table(data, widths, header=True, align_center_from=1):
    t = Table(data, colWidths=[w*cm for w in widths], repeatRows=1 if header else 0)
    st = [("GRID", (0,0), (-1,-1), 0.5, colors.black), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
          ("TOPPADDING", (0,0), (-1,-1), 3), ("BOTTOMPADDING", (0,0), (-1,-1), 3)]
    if header: st.append(("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E6E6E6")))
    t.setStyle(TableStyle(st)); return t

def acc(stage, model):
    r = R[(R.stage == stage) & (R.model == model)]
    return pct(r.accuracy.iloc[0]) if len(r) else "-"
def f1(stage, model):
    r = R[(R.stage == stage) & (R.model == model)]
    return f"{r.f1_macro.iloc[0]:.3f}".replace(".", ",") if len(r) else "-"

story = []
# ---------------- Cover ----------------
story += [Spacer(1, 1.2*cm), P("Implementasi Intrusion Detection System dengan Machine Learning:<br/>Replikasi Notebook \u201cUnderstanding Intrusion Detection\u201d pada Dataset NSL-KDD", ctitle),
          Spacer(1, 1.3*cm), Image("assets/img-000.png", width=5.6*cm, height=5.6*cm*ImageReader("assets/img-000.png").getSize()[1]/ImageReader("assets/img-000.png").getSize()[0], hAlign="CENTER"),
          Spacer(1, 2.0*cm), P("Disusun oleh:", ccenter), P("Juan Mesyiakh Orydex &nbsp;&nbsp; 103112430035", ccenter),
          Spacer(1, 3.0*cm), P("PROGRAM STUDI S1 INFORMATIKA<br/>FAKULTAS INFORMATIKA<br/>TELKOM UNIVERSITY PURWOKERTO<br/>2026", ccenterb),
          NextPageTemplate("main"), PageBreak()]

# ---------------- 1 ----------------
story += [P("1. Pendahuluan", h1),
 P("Intrusion Detection System (IDS) adalah sistem yang memantau lalu lintas jaringan untuk mengenali aktivitas yang mencurigakan. Pendekatan machine learning dipakai agar sistem dapat mempelajari pola serangan dari data, bukan hanya mengandalkan aturan tulisan tangan. Tugas pada Week 14 meminta mahasiswa mempelajari notebook <i>Understanding Intrusion Detection</i> di Kaggle, mengimplementasikannya ulang, mengunggahnya ke GitHub, dan menyusun laporan dalam bentuk PDF."),
 P("Notebook referensi mengklasifikasikan koneksi jaringan ke lima kelas, yaitu <i>normal</i>, <i>dos</i>, <i>probe</i>, <i>r2l</i>, dan <i>u2r</i>. Alurnya meliputi preprocessing, tiga tahap seleksi fitur (standar deviasi, ensemble, dan korelasi), lalu perbandingan beberapa model. Laporan ini menjelaskan alur tersebut, perubahan yang dilakukan pada implementasi ulang, serta hasil percobaannya."),
 P("Kode sumber dan notebook tersedia di repositori GitHub: " + args.github)]

# ---------------- 2 ----------------
story += [P("2. Dataset", h1),
 P("Data berasal dari NSL-KDD (Tavallaee et al., 2009), versi perbaikan dari KDD Cup 99 yang membuang record duplikat. Setiap record berisi 41 fitur koneksi jaringan (misalnya <i>duration</i>, <i>protocol_type</i>, <i>src_bytes</i>, dan <i>serror_rate</i>) dan satu label. Label serangan asli dikelompokkan menjadi empat kategori ditambah <i>normal</i>:"),
 B("<b>dos</b> (denial of service), misalnya neptune, smurf, dan back;"),
 B("<b>probe</b>, yaitu pemindaian jaringan seperti satan, ipsweep, dan nmap;"),
 B("<b>r2l</b> (remote to local), yaitu akses tanpa izin dari mesin jarak jauh seperti guess_passwd dan warezclient;"),
 B("<b>u2r</b> (user to root), yaitu peningkatan hak akses seperti buffer_overflow dan rootkit."),
 P("Dataset Kaggle yang dipakai notebook referensi berformat sama (data latih 125.973 baris, data uji 10.000 baris, 42 kolom dengan target <i>xAttack</i>). Berkas Kaggle tidak dapat diunduh dalam lingkungan pengerjaan ini, sehingga dataset disusun ulang dari NSL-KDD: data latih adalah KDDTrain+ (125.973 baris, sama dengan jumlah baris pada notebook referensi) dan data uji adalah 10.000 sampel acak (seed 42) dari KDDTest+. Karena sampel uji tidak identik dengan milik notebook referensi, angka akurasi pada laporan ini tidak bisa dibandingkan satu per satu secara persis dengan angka di notebook referensi.")]
ctr, cte = S["class_counts_train"], S["class_counts_test"]
order = ["normal", "dos", "probe", "r2l", "u2r"]
rows = [[P("Kelas", cellb), P("Data latih", cellcb), P("%", cellcb), P("Data uji", cellcb), P("%", cellcb)]]
for k in order:
    rows.append([P(k, cell), P(num(ctr[k]), cellc), P(f"{ctr[k]/125973*100:.1f}".replace(".", ","), cellc), P(num(cte[k]), cellc), P(f"{cte[k]/10000*100:.1f}".replace(".", ","), cellc)])
story += [KeepTogether([P("Tabel 1. Distribusi kelas pada data latih dan data uji", capt), table(rows, [3.5, 3.2, 2.2, 3.2, 2.2])]), Spacer(1, 6),
          P("Kelas <i>r2l</i> hanya 0,8% dari data latih tetapi 12,9% dari data uji, sedangkan <i>u2r</i> sangat sedikit pada keduanya. Ketidakseimbangan dan pergeseran distribusi ini berpengaruh pada hasil, seperti dibahas pada bagian 4."),
          fig("figures/01_distribusi_kelas.png", 14)]

# ---------------- 3 ----------------
story += [P("3. Implementasi", h1),
 P("Implementasi menggunakan Python dengan pandas, scikit-learn, matplotlib, dan seaborn. Seluruh langkah ada pada notebook <i>ids_machine_learning.ipynb</i>."),
 P("3.1 Preprocessing", h2),
 P("Tiga fitur kategorikal (<i>protocol_type</i>, <i>service</i>, <i>flag</i>) diubah menjadi angka dengan <i>OrdinalEncoder</i> yang hanya di-fit pada data latih. Kategori yang belum pernah muncul di data latih diberi kode -1. Label target diubah dengan <i>LabelEncoder</i> (dos=0, normal=1, probe=2, r2l=3, u2r=4). Tidak ada nilai kosong pada data."),
 P("3.2 Seleksi fitur", h2),
 B("<b>Standar deviasi.</b> Fitur <i>num_outbound_cmds</i> memiliki standar deviasi 0 (nilainya konstan) sehingga dibuang dari semua percobaan. Dari fitur numerik kontinu, sembilan fitur dengan standar deviasi terkecil berikutnya (" + ", ".join(S["std_dropped"]) + ") dibuang pada percobaan kedua."),
 B("<b>Ensemble.</b> Empat model ensemble dilatih pada seluruh fitur, lalu diambil <i>feature_importances_</i>-nya. Dua belas fitur terpenting dari tiap model digabung dan duplikatnya dihapus, menghasilkan " + str(len(S["selected_features"])) + " fitur."),
 B("<b>Korelasi.</b> Pada heatmap korelasi, pasangan fitur dengan |korelasi| di atas 0,9 dianggap redundan. Tiga fitur dibuang (" + ", ".join(S["corr_dropped"]) + "), karena berkorelasi 0,98 dengan <i>dst_host_serror_rate</i>. Fitur final berjumlah " + str(len(S["final_features"])) + "."),
 KeepTogether([fig("figures/02_feature_importance.png", 15), P("Gambar 1. Tingkat kepentingan fitur menurut empat model ensemble", cap)]),
 KeepTogether([fig("figures/03_korelasi.png", 11), P("Gambar 2. Heatmap korelasi antar fitur hasil seleksi ensemble", cap)]),
 P("3.3 Model dan skenario percobaan", h2),
 P("Tiga skenario dibandingkan: (1) seluruh 40 fitur, (2) tanpa fitur berstandar deviasi kecil (31 fitur), dan (3) fitur final hasil ensemble dan korelasi (19 fitur). Model yang diuji: Linear Regression sebagai baseline, AdaBoost (100 estimator, decision tree), Random Forest (10 pohon, kriteria entropy), Extra Trees (10 pohon, kriteria gini), Gradient Boosting (200 estimator, learning rate 0,1), dan pada skenario 3 ditambah MLP. Evaluasi memakai <i>accuracy</i> seperti notebook referensi dan ditambah <i>macro F1</i> karena kelas sangat tidak seimbang."),
 P("3.4 Perbedaan dari notebook referensi", h2),
 B("Encoder di-fit hanya pada data latih. Notebook referensi memanggil <i>fit_transform</i> pada data latih dan data uji secara terpisah, sehingga kode angka kategori bisa berbeda antara kedua data."),
 B("Parameter yang sudah dihapus pada scikit-learn versi baru diganti: <i>base_estimator</i> menjadi <i>estimator</i>, <i>max_features='auto'</i> menjadi <i>'sqrt'</i>, dan <i>loss='deviance'</i> memakai nilai bawaan <i>log_loss</i>. Seed acak ditetapkan (42) agar hasil dapat diulang."),
 B("Fitur yang dibuang karena korelasi dipilih otomatis dengan ambang 0,9, sedangkan notebook referensi memilih tiga fitur secara manual dari heatmap (<i>flag</i>, <i>dst_host_serror_rate</i>, <i>serror_rate</i>). Hasil seleksinya karena itu berbeda."),
 B("Skor Linear Regression pada notebook referensi adalah R<super>2</super>, bukan akurasi. Di sini keduanya dicatat (akurasi dihitung dari prediksi yang dibulatkan ke kelas terdekat)."),
 B("MLP diberi <i>StandardScaler</i>, ukuran hidden layer diperkecil menjadi (256, 128, 64), dan memakai <i>early stopping</i> supaya waktu latih wajar di CPU tunggal. Notebook referensi memakai (1000, 300, 300) tanpa scaling."),
 B("Pada percobaan 3, Gradient Boosting dengan seed 42 gagal konvergen (akurasi pada data latih hanya 0,18, akurasi uji 24,07%). Notebook ini mendeteksi kasus seperti itu (akurasi latih di bawah 0,5) lalu melatih ulang dengan seed berikutnya; seed 43 menghasilkan model normal. Kejadian ini dicatat di <i>results/results.csv</i>. Pengujian terpisah dengan seed 0 dan 1 memberi akurasi uji 75,35% dan 76,14%, jadi masalahnya khusus pada seed tersebut dan bukan pada fitur atau datanya.")]

# ---------------- 4 ----------------
story += [CondPageBreak(7*cm), P("4. Hasil dan Pembahasan", h1)]
models1 = ["Linear Regression", "AdaBoost", "RandomForest", "ExtraTrees", "GradientBoost", "MLP"]
rows = [[P("Model", cellb), P("1. Semua fitur (40)", cellcb), P("2. Tanpa std kecil (31)", cellcb), P("3. Fitur final (19)", cellcb)]]
for m in models1:
    rows.append([P(m, cell), P(acc("first", m), cellc), P(acc("second", m), cellc), P(acc("final", m), cellc)])
story += [KeepTogether([P("Tabel 2. Accuracy pada data uji (10.000 sampel)", capt), table(rows, [4.0, 3.8, 4.2, 3.6]),
          P("Catatan: baris Linear Regression adalah akurasi dari prediksi yang dibulatkan. Gradient Boosting pada skenario 3 memakai seed 43 (lihat bagian 3.4).", ParagraphStyle("n", parent=body, fontSize=10, leading=13, spaceBefore=3))]),
          Spacer(1, 4)]
rows = [[P("Model", cellb), P("1. Semua fitur", cellcb), P("2. Tanpa std kecil", cellcb), P("3. Fitur final", cellcb)]]
for m in models1:
    rows.append([P(m, cell), P(f1("first", m), cellc), P(f1("second", m), cellc), P(f1("final", m), cellc)])
story += [KeepTogether([P("Tabel 3. Macro F1 pada data uji", capt), table(rows, [4.0, 3.8, 4.2, 3.6])]), Spacer(1, 8),
          KeepTogether([fig("figures/04_perbandingan_akurasi.png", 16), P("Gambar 3. Perbandingan accuracy pada tiga skenario percobaan", cap)])]

fin = R[(R.stage == "final") & (R.model != "Linear Regression")]
bm = fin.loc[fin.accuracy.idxmax()]; fm = fin.loc[fin.train_seconds.idxmin()]
lrr = R[(R.stage == "first") & (R.model == "Linear Regression")].r2.iloc[0]
story += [P("4.1 Perbandingan model", h2),
 P(f"Pada skenario 3, model dengan akurasi tertinggi adalah {bm.model} ({pct(bm.accuracy)}, waktu latih {d(bm.train_seconds,1)} detik), sedangkan model tercepat adalah {fm.model} ({pct(fm.accuracy)}, waktu latih {d(fm.train_seconds,1)} detik). Selisih akurasi antara keduanya hanya sekitar satu poin persen, sementara waktu latihnya berbeda ratusan kali lipat. Jika kecepatan lebih diutamakan, Extra Trees adalah pilihan yang masuk akal."),
 P("Linear Regression jelas paling lemah. Pada skenario 1 R<super>2</super>-nya hanya " + d(lrr) + " dan akurasinya " + acc("first", "Linear Regression") + ". Ini wajar karena Linear Regression adalah model regresi yang memperlakukan kode kelas sebagai angka berurutan, padahal kelasnya bersifat kategorikal."),
 P("4.2 Pengaruh seleksi fitur", h2),
 P("Akurasi model berbasis pohon berada di kisaran 75% sampai 77% pada ketiga skenario, dan tidak ada pola naik yang konsisten saat fitur dikurangi: Random Forest turun dari " + acc("first", "RandomForest") + " ke " + acc("final", "RandomForest") + ", sedangkan Gradient Boosting naik dari " + acc("first", "GradientBoost") + " ke " + acc("final", "GradientBoost") + ". Dengan satu kali percobaan per model dan satu pembagian data, selisih satu sampai dua poin persen seperti ini belum cukup untuk menyimpulkan bahwa seleksi fitur meningkatkan atau menurunkan akurasi. Manfaat yang jelas hanyalah jumlah fitur berkurang dari 40 menjadi 19 dengan akurasi yang kurang lebih sama, sehingga model lebih ringan. Kesimpulan ini sejalan dengan catatan pada notebook referensi."),
 P("4.3 Kinerja per kelas", h2)]
rows = [[P("Kelas", cellb), P("Precision", cellcb), P("Recall", cellcb), P("F1-score", cellcb), P("Jumlah uji", cellcb)]]
names = ["dos", "normal", "probe", "r2l", "u2r"]
for k in names:
    c = CR[k]; rows.append([P(k, cell)] + [P(f"{c[x]:.3f}".replace(".", ","), cellc) for x in ("precision", "recall", "f1-score")] + [P(num(int(c["support"])), cellc)])
rows.append([P("macro avg", cellb)] + [P(f"{CR['macro avg'][x]:.3f}".replace(".", ","), cellcb) for x in ("precision", "recall", "f1-score")] + [P("10.000", cellcb)])
story += [KeepTogether([P(f"Tabel 4. Classification report model {bm.model} pada skenario 3", capt), table(rows, [3.2, 2.8, 2.8, 2.8, 3.0])]), Spacer(1, 8),
 P("Akurasi keseluruhan tampak cukup baik, tetapi recall per kelas sangat timpang. Kelas <i>dos</i> dan <i>normal</i> dikenali dengan baik (recall " + d(CR['dos']['recall']) + " dan " + d(CR['normal']['recall']) + "), sedangkan <i>r2l</i> hanya " + d(CR['r2l']['recall']) + " dan <i>u2r</i> " + d(CR['u2r']['recall']) + ". Artinya sebagian besar serangan r2l dan u2r lolos dan dianggap lalu lintas biasa, yang berbahaya pada IDS sungguhan. Penyebab yang masuk akal adalah dua hal: kedua kelas itu sangat sedikit pada data latih (0,8% dan 0,04%), dan data uji KDDTest+ memuat jenis serangan yang tidak ada di data latih. Dugaan ini tidak diuji secara terpisah pada percobaan ini."),
 KeepTogether([fig("figures/05_confusion_matrix.png", 7.2), P(f"Gambar 4. Confusion matrix {bm.model} pada skenario 3", cap)])]

# ---------------- 5 ----------------
story += [P("5. Kesimpulan", h1),
 P("Notebook referensi berhasil diimplementasikan ulang dengan beberapa perbaikan: encoding yang konsisten antara data latih dan uji, parameter yang sesuai scikit-learn versi baru, seed acak tetap, dan metrik tambahan. Model berbasis pohon (AdaBoost, Random Forest, Extra Trees, Gradient Boosting) mencapai akurasi sekitar 75% sampai 77% pada data uji, jauh di atas Linear Regression. Seleksi fitur mengurangi jumlah fitur dari 40 menjadi 19 tanpa perubahan akurasi yang konsisten."),
 P("Keterbatasan utama adalah rendahnya recall untuk kelas r2l dan u2r. Untuk pengembangan berikutnya dapat dicoba penanganan ketidakseimbangan kelas (misalnya <i>class_weight</i> atau oversampling), evaluasi dengan beberapa seed atau validasi silang, dan penyetelan hyperparameter. Hasil laporan ini juga belum diukur pada dataset Kaggle yang asli, sehingga angkanya tidak boleh dianggap sama dengan angka pada notebook referensi.")]

# ---------------- Pustaka ----------------
story += [P("6. Daftar Pustaka", h1),
 P("Kaggle. (t.t.). <i>Understanding intrusion detection</i> [Notebook]. Diakses 18 Desember 2026, dari https://www.kaggle.com/nidhirastogi/intrusion-detection/data", ref),
 P("Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, E. (2011). Scikit-learn: Machine learning in Python. <i>Journal of Machine Learning Research, 12</i>, 2825\u20132830.", ref),
 P("Tavallaee, M., Bagheri, E., Lu, W., & Ghorbani, A. A. (2009). A detailed analysis of the KDD CUP 99 data set. <i>2009 IEEE Symposium on Computational Intelligence for Security and Defense Applications</i>, 1\u20136. https://doi.org/10.1109/CISDA.2009.5356528", ref)]

# ---------------- Build ----------------
def footer(c, d):
    c.setFont(F, 11); c.drawCentredString(A4[0]/2, 1.3*cm, str(d.page - 1))

doc = BaseDocTemplate(args.out, pagesize=A4, leftMargin=3*cm, rightMargin=3*cm, topMargin=2.5*cm, bottomMargin=2.5*cm,
                      title="Implementasi IDS dengan Machine Learning", author="Juan Mesyiakh Orydex")
fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
doc.addPageTemplates([PageTemplate(id="cover", frames=[fr]), PageTemplate(id="main", frames=[fr], onPage=footer)])
doc.build(story)
print("OK:", args.out)
