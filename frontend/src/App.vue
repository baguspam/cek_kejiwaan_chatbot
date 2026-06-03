<script setup>
import { computed, onMounted, ref } from 'vue'
import { API_BASE_URL, apiGet, apiPost } from './api'

const currentPage = ref('login')
const health = ref(null)
const patients = ref([])
const emotions = ref([])
const currentPatient = ref(JSON.parse(localStorage.getItem('patient') || 'null'))
const token = ref(localStorage.getItem('token') || '')
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const selectedPatientId = ref(currentPatient.value?.id || '')
const result = ref(null)
const durationSeconds = ref(180)
const story = ref('Akhir-akhir ini saya merasa sangat lelah dan bingung. Saya takut keputusan yang saya ambil salah. Saya merasa tertekan karena pekerjaan tidak selesai-selesai, sementara orang lain terlihat lebih sukses. Saya iri, malu, dan kecewa pada diri sendiri. Saya juga merasa bersalah karena sering marah kepada orang terdekat. Semuanya terasa buntu dan saya hampir menyerah.')

const loginForm = ref({
  email: '',
  password: '',
})

const registerForm = ref({
  email: '',
  name: '',
  ktp: '',
  birth_date: '',
  gender: '',
  password: '',
})

const selectedPatient = computed(() => {
  if (currentPatient.value) return currentPatient.value
  return patients.value.find((item) => item.id === selectedPatientId.value) || null
})

const calculatedAge = computed(() => calculateAge(registerForm.value.birth_date))

const activePatients = computed(() => patients.value.length)

const totalPatients = computed(() => patients.value.length)

const historyCount = computed(() => result.value ? 1 : 0)

const activeResults = computed(() => {
  return (result.value?.results || []).filter((item) => Number(item.raw_score) > 0)
})

const topResult = computed(() => activeResults.value[0] || null)

const riskLabel = computed(() => {
  const risk = result.value?.risk_level
  if (risk === 'high') return 'Tinggi'
  if (risk === 'medium') return 'Sedang'
  if (risk === 'low') return 'Rendah'
  return '-'
})

function calculateAge(birthDate) {
  if (!birthDate) return ''
  const birth = new Date(birthDate)
  if (Number.isNaN(birth.getTime())) return ''
  const today = new Date()
  let age = today.getFullYear() - birth.getFullYear()
  const beforeBirthday =
    today.getMonth() < birth.getMonth() ||
    (today.getMonth() === birth.getMonth() && today.getDate() < birth.getDate())
  if (beforeBirthday) age -= 1
  return age >= 0 ? age : ''
}

function clearMessages() {
  errorMessage.value = ''
  successMessage.value = ''
}

function setSession(data) {
  token.value = data.token
  currentPatient.value = data.patient
  selectedPatientId.value = data.patient.id
  localStorage.setItem('token', data.token)
  localStorage.setItem('patient', JSON.stringify(data.patient))
  currentPage.value = 'home'
}

function logout() {
  token.value = ''
  currentPatient.value = null
  selectedPatientId.value = ''
  result.value = null
  localStorage.removeItem('token')
  localStorage.removeItem('patient')
  currentPage.value = 'login'
}

async function loadInitialData() {
  clearMessages()
  try {
    const [healthData, patientsData, emotionsData] = await Promise.all([
      apiGet('/health'),
      apiGet('/patients'),
      apiGet('/emotions'),
    ])
    health.value = healthData
    patients.value = patientsData || []
    emotions.value = emotionsData || []
  } catch (error) {
    errorMessage.value = error.message
  }
}

async function login() {
  clearMessages()
  loading.value = true
  try {
    const data = await apiPost('/auth/login', {
      email: loginForm.value.email,
      password: loginForm.value.password,
    })
    setSession(data)
    successMessage.value = 'Login berhasil.'
    await loadInitialData()
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

async function register() {
  clearMessages()
  loading.value = true
  try {
    const data = await apiPost('/auth/register', {
      email: registerForm.value.email,
      name: registerForm.value.name,
      ktp: registerForm.value.ktp,
      birth_date: registerForm.value.birth_date,
      gender: registerForm.value.gender,
      password: registerForm.value.password,
    })
    setSession(data)
    successMessage.value = 'Registrasi berhasil.'
    registerForm.value = { email: '', name: '', ktp: '', birth_date: '', gender: '', password: '' }
    await loadInitialData()
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

async function analyzeStory() {
  clearMessages()
  result.value = null

  if (!story.value.trim()) {
    errorMessage.value = 'Cerita pasien tidak boleh kosong.'
    return
  }

  loading.value = true
  try {
    result.value = await apiPost('/emotions/analyze', {
      text: story.value,
      patient_id: selectedPatientId.value || null,
      duration_seconds: Number(durationSeconds.value) || 60,
      input_method: 'text',
    })
    currentPage.value = 'result'
  } catch (error) {
    errorMessage.value = error.message
  } finally {
    loading.value = false
  }
}

function openDiagnosa() {
  selectedPatientId.value = currentPatient.value?.id || selectedPatientId.value
  currentPage.value = 'diagnosa'
}

onMounted(() => {
  if (currentPatient.value) currentPage.value = 'home'
  loadInitialData()
})
</script>

<template>
  <main class="app-shell">
    <div v-if="errorMessage" class="toast error">{{ errorMessage }}</div>
    <div v-if="successMessage" class="toast success">{{ successMessage }}</div>

    <section v-if="currentPage === 'login'" class="auth-page">
      <div class="auth-brand">
        <div class="brand-badge">🧠</div>
        <p>Chatbot Kejiwaan</p>
        <h1>Masuk untuk memulai diagnosa emosi negatif</h1>
        <span>API: {{ API_BASE_URL }}</span>
      </div>

      <form class="auth-card" @submit.prevent="login">
        <h2>Login Pasien</h2>
        <label>
          Email
          <input v-model="loginForm.email" type="email" required placeholder="pasien@email.com" />
        </label>
        <label>
          Password
          <input v-model="loginForm.password" type="password" required placeholder="Minimal 6 karakter" />
        </label>
        <button class="btn primary full" :disabled="loading" type="submit">
          {{ loading ? 'Memproses...' : 'Login' }}
        </button>
        <p class="switch-text">
          Belum punya akun?
          <button type="button" @click="currentPage = 'register'">Daftar pasien</button>
        </p>
      </form>
    </section>

    <section v-else-if="currentPage === 'register'" class="auth-page register-layout">
      <div class="auth-brand">
        <div class="brand-badge">📋</div>
        <p>Registrasi Pasien</p>
        <h1>Isi data pasien untuk membuat akun</h1>
        <span>Usia akan dihitung otomatis dari tanggal lahir.</span>
      </div>

      <form class="auth-card register-card" @submit.prevent="register">
        <h2>Daftar Pasien</h2>
        <div class="form-grid two">
          <label>
            Email
            <input v-model="registerForm.email" type="email" required placeholder="pasien@email.com" />
          </label>
          <label>
            Nama Pasien
            <input v-model="registerForm.name" required placeholder="Nama lengkap" />
          </label>
          <label>
            No. KTP
            <input v-model="registerForm.ktp" required placeholder="Nomor KTP / ID pasien" />
          </label>
          <label>
            Tanggal Lahir
            <input v-model="registerForm.birth_date" type="date" required />
          </label>
          <label>
            Jenis Kelamin
            <select v-model="registerForm.gender" required>
              <option value="" disabled>Pilih jenis kelamin</option>
              <option value="male">Laki-laki</option>
              <option value="female">Perempuan</option>
            </select>
          </label>
          <label>
            Usia Otomatis
            <input :value="calculatedAge ? `${calculatedAge} tahun` : '-'" disabled />
          </label>
          <label class="full">
            Password
            <input v-model="registerForm.password" type="password" minlength="6" required placeholder="Minimal 6 karakter" />
          </label>
        </div>
        <button class="btn primary full" :disabled="loading" type="submit">
          {{ loading ? 'Menyimpan...' : 'Daftar & Masuk' }}
        </button>
        <p class="switch-text">
          Sudah punya akun?
          <button type="button" @click="currentPage = 'login'">Login</button>
        </p>
      </form>
    </section>

    <section v-else-if="currentPage === 'home'" class="home-page">
      <nav class="topbar">
        <div>
          <strong>{{ currentPatient?.name || 'Pasien' }}</strong>
          <small>{{ currentPatient?.email || 'Dashboard pasien' }}</small>
        </div>
        <button class="btn ghost" type="button" @click="logout">Logout</button>
      </nav>

      <header class="dashboard-title">
        <h1>Dashboard</h1>
        <p>Diagnosa Emosi Negatif</p>
      </header>

      <div class="dashboard-grid">
        <button class="dash-card blue" type="button">
          <span class="card-icon">👤</span>
          <strong>Pasien Aktif</strong>
          <b>{{ activePatients }}</b>
        </button>
        <button class="dash-card purple" type="button" @click="currentPage = 'history'">
          <span class="card-icon">📋</span>
          <strong>Riwayat Pasien</strong>
          <b>{{ historyCount || '' }}</b>
        </button>
        <button class="dash-card green" type="button" @click="openDiagnosa">
          <span class="card-icon">🩺</span>
          <strong>Diagnosa</strong>
          <b></b>
        </button>
        <button class="dash-card orange" type="button">
          <span class="card-icon">👥</span>
          <strong>Total Pasien</strong>
          <b>{{ totalPatients }}</b>
        </button>
      </div>
    </section>

    <section v-else-if="currentPage === 'diagnosa'" class="content-page">
      <nav class="topbar">
        <button class="btn ghost" type="button" @click="currentPage = 'home'">← Dashboard</button>
        <button class="btn ghost" type="button" @click="logout">Logout</button>
      </nav>

      <div class="panel input-panel">
        <div class="panel-header">
          <div>
            <p class="eyebrow">Cerita / Transkrip</p>
            <h2>Input cerita pasien</h2>
            <small>{{ selectedPatient?.name }} · usia {{ selectedPatient?.age || '-' }} tahun</small>
          </div>
          <label class="duration-input">
            Durasi detik
            <input v-model="durationSeconds" type="number" min="1" />
          </label>
        </div>

        <textarea v-model="story" class="story-input" placeholder="Tulis cerita pasien di sini..."></textarea>

        <div class="actions-row">
          <button class="btn secondary" type="button" @click="story = ''">Bersihkan</button>
          <button class="btn primary" type="button" :disabled="loading" @click="analyzeStory">
            {{ loading ? 'Menganalisis...' : 'Analisis Emosi' }}
          </button>
        </div>
      </div>
    </section>

    <section v-else-if="currentPage === 'result'" class="content-page">
      <nav class="topbar">
        <button class="btn ghost" type="button" @click="currentPage = 'diagnosa'">← Kembali</button>
        <button class="btn ghost" type="button" @click="currentPage = 'home'">Dashboard</button>
      </nav>

      <div class="result-grid" v-if="result">
        <div class="summary-card">
          <p class="eyebrow">Ringkasan</p>
          <h2>{{ topResult?.label || 'Belum ada emosi terdeteksi' }}</h2>
          <p>Emosi dominan berdasarkan jumlah kata yang cocok.</p>
          <div class="metric-row">
            <div><strong>{{ result.total_words }}</strong><span>Total kata</span></div>
            <div><strong>{{ result.total_score }}</strong><span>Total skor</span></div>
            <div><strong>{{ riskLabel }}</strong><span>Risiko</span></div>
          </div>
        </div>

        <div class="chart-card">
          <div class="panel-header compact">
            <div>
              <p class="eyebrow">Hasil Perhitungan</p>
              <h2>Emosi Negatif</h2>
            </div>
          </div>

          <div class="empty-state" v-if="activeResults.length === 0">
            Tidak ada keyword emosi yang cocok dari cerita pasien.
          </div>

          <div v-else class="bar-list">
            <div v-for="item in result.results" :key="item.code" class="bar-item">
              <div class="bar-label">
                <strong>{{ item.label }}</strong>
                <span>{{ item.raw_score }} skor · {{ item.percentage }}%</span>
              </div>
              <div class="bar-track">
                <div
                  class="bar-fill"
                  :style="{ width: `${Math.max(item.percentage, item.raw_score > 0 ? 4 : 0)}%`, backgroundColor: item.color || '#5d89b8' }"
                ></div>
              </div>
              <div class="keyword-list" v-if="item.matched_keywords.length">
                <span v-for="keyword in item.matched_keywords" :key="`${item.code}-${keyword.keyword}`">
                  {{ keyword.keyword }} ×{{ keyword.count }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section v-else-if="currentPage === 'history'" class="content-page">
      <nav class="topbar">
        <button class="btn ghost" type="button" @click="currentPage = 'home'">← Dashboard</button>
      </nav>
      <div class="panel">
        <p class="eyebrow">Riwayat Pasien</p>
        <h2>Riwayat sementara</h2>
        <p class="muted">Untuk saat ini halaman ini menampilkan hasil terakhir. Penyimpanan riwayat detail bisa ditambahkan di endpoint sessions.</p>
        <button class="btn primary" type="button" @click="result ? currentPage = 'result' : currentPage = 'diagnosa'">
          {{ result ? 'Lihat Hasil Terakhir' : 'Mulai Diagnosa' }}
        </button>
      </div>
    </section>
  </main>
</template>
