document.addEventListener("DOMContentLoaded", () => {
    // ============ NAVBAR SCROLL EFFECT ============
    const navbar = document.getElementById("navbar");
    
    function handleNavScroll() {
        if (window.scrollY > 50) {
            navbar.classList.add("scrolled");
        } else {
            navbar.classList.remove("scrolled");
        }
    }
    
    window.addEventListener("scroll", handleNavScroll);
    handleNavScroll(); // Run on page load

    // ============ MOBILE NAV TOGGLE ============
    const navToggle = document.getElementById("navToggle");
    const navMenu = document.getElementById("navMenu");

    if (navToggle) {
        navToggle.addEventListener("click", () => {
            navToggle.classList.toggle("active");
            navMenu.classList.toggle("open");
        });

        // Tutup menu saat klik link navigasi (mobile)
        document.querySelectorAll(".nav-link").forEach(link => {
            link.addEventListener("click", () => {
                navToggle.classList.remove("active");
                navMenu.classList.remove("open");
            });
        });

        // Tutup menu saat klik di luar area menu
        document.addEventListener("click", (e) => {
            if (!navMenu.contains(e.target) && !navToggle.contains(e.target)) {
                navToggle.classList.remove("active");
                navMenu.classList.remove("open");
            }
        });
    }

    // ============ SCROLL ANIMATION (Fade-in on Scroll) ============
    const animatedElements = document.querySelectorAll(".animate-on-scroll");

    if (animatedElements.length > 0) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("visible");
                    observer.unobserve(entry.target); // Hanya trigger sekali
                }
            });
        }, {
            threshold: 0.1,   // Trigger saat 10% elemen terlihat
            rootMargin: "0px 0px -50px 0px"
        });

        animatedElements.forEach(el => observer.observe(el));
    }

    // ============ PREDICTION FORM LOGIC ============
    const predictForm = document.getElementById("predictForm");

    // Fungsi untuk memuat histori rekomendasi dari server
    async function loadHistory() {
        const historyBody = document.getElementById("historyBody");
        if (!historyBody) return;

        try {
            const res = await fetch('/history');
            const data = await res.json();

            if (data.length === 0) {
                historyBody.innerHTML = '<tr id="historyEmpty"><td colspan="5" class="history-empty">Belum ada data rekomendasi. Lakukan prediksi pertama Anda!</td></tr>';
                return;
            }

            historyBody.innerHTML = data.map(item => {
                // Tentukan badge warna berdasarkan sisa hari
                let badgeClass = "badge-safe";
                let badgeText = item.prediksi_hari + " hari";
                if (item.prediksi_hari <= 1) {
                    badgeClass = "badge-danger";
                } else if (item.prediksi_hari <= 3) {
                    badgeClass = "badge-warning";
                }

                return `<tr>
                    <td>${item.tanggal}</td>
                    <td>${item.tds} ppm</td>
                    <td>${item.pakan} kali</td>
                    <td>${item.hari_sejak_kuras} hari</td>
                    <td><span class="history-badge ${badgeClass}">${badgeText}</span></td>
                </tr>`;
            }).join('');

        } catch (err) {
            console.error("Gagal memuat histori:", err);
        }
    }

    // Muat histori saat halaman pertama kali dibuka
    loadHistory();

    // Hanya jalankan logic prediksi jika form ada di halaman ini
    if (predictForm) {
        const submitBtn = document.getElementById("submitBtn");
        const btnText = document.getElementById("btnText");
        const spinner = document.getElementById("spinner");
        
        const resultCard = document.getElementById("resultCard");
        const errorBox = document.getElementById("errorBox");

        // Element untuk meng-inject nilai hasil dari Flask/Backend
        const resTDS = document.getElementById("resTDS");
        const resPakan = document.getElementById("resPakan");
        const resKuras = document.getElementById("resKuras");
        const resDays = document.getElementById("resDays");
        const resMessage = document.getElementById("resMessage");
        const daysCircle = document.getElementById("daysCircle");

        // Fungsi trigger ketika form disubmit
        predictForm.addEventListener("submit", async (e) => {
            // Mencegah form merefresh halaman
            e.preventDefault();

            // 1. Ambil nilai masukan dari Field Input
            const tdsValue = document.getElementById("tdsInput").value;
            const pakanValue = document.getElementById("pakanInput").value;

            // 2. Modifikasi antarmuka: Tampilkan status loading spinner
            submitBtn.disabled = true;
            btnText.textContent = "⏳ Memproses Data...";
            spinner.style.display = "block";
            
            resultCard.style.display = "none";   // Sembunyikan hasil lama
            errorBox.style.display = "none";      // Sembunyikan error lama

            try {
                // 3. Kirim request ke Flask Backend via Fetch API
                const response = await fetch('/predict', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ tds: tdsValue, pakan: pakanValue })
                });

                // Urai JSON balasan dari server
                const result = await response.json();

                // Cek error dari server
                if (!response.ok) {
                    throw new Error(result.error || "Terjadi kesalahan internal pada server model!");
                }

                // 4. Inject hasil ke elemen HTML
                resTDS.textContent = result.tds + " ppm";
                resPakan.textContent = result.pemberian_pakan + " kali";
                resKuras.textContent = result.hari_sejak_kuras + " hari";
                
                resDays.textContent = result.prediksi_hari;
                resMessage.textContent = result.pesan;

                // 5. Ubah warna circle berdasarkan level urgensi
                daysCircle.classList.remove("warning-level", "danger-level");
                if (result.prediksi_hari <= 1) {
                    daysCircle.classList.add("danger-level");
                } else if (result.prediksi_hari <= 3) {
                    daysCircle.classList.add("warning-level");
                }

                // 6. Tampilkan kartu hasil dengan animasi
                resultCard.style.display = "block";
                resultCard.classList.remove("visible");
                // Trigger reflow agar animasi berjalan ulang
                void resultCard.offsetWidth;
                resultCard.classList.add("animate-on-scroll", "visible");
                
                // Scroll ke hasil pada layar kecil
                resultCard.scrollIntoView({ behavior: "smooth", block: "nearest" });

                // 7. Refresh tabel histori setelah prediksi berhasil
                loadHistory();

            } catch (error) {
                console.error("Kesalahan Detil:", error);
                // Menampilkan info error di form
                errorBox.textContent = error.message;
                errorBox.style.display = "block";
            } finally {
                // 8. Reset UI tombol ke kondisi normal
                submitBtn.disabled = false;
                btnText.textContent = "🔬 Prediksi Kelayakan";
                spinner.style.display = "none";
            }
        });
    }
});
