/* ==========================================================================
   FIREBASE AUTHENTICATION & ANALYTICS MODULE - Mini OSM
   ========================================================================== */

const firebaseConfig = {
  apiKey:            "AIzaSyDnjSgxjkiKlCNdtkQhXr3OJUQYuSCYejI",
  authDomain:        "mini-osm.firebaseapp.com",
  projectId:         "mini-osm",
  storageBucket:     "mini-osm.firebasestorage.app",
  messagingSenderId: "802832358664",
  appId:             "1:802832358664:web:bc65bb8bac9a01b1f720bd",
  measurementId:     "G-W95MBEYVG0"
};

// ── State ─────────────────────────────────────────────────────────────────────
let firebaseAuth = null;
let analytics    = null;
let currentUser  = null;

// ── Firebase Başlatma ─────────────────────────────────────────────────────────
function initFirebase() {
  try {
    if (typeof firebase === "undefined") {
      console.warn("⚠️ Firebase SDK henüz yüklenmedi.");
      return;
    }
    if (!firebase.apps.length) {
      firebase.initializeApp(firebaseConfig);
    }
    firebaseAuth = firebase.auth();
    if (firebaseConfig.measurementId && typeof firebase.analytics === "function") {
      analytics = firebase.analytics();
      console.log("✅ Firebase Analytics başlatıldı.");
    }
    console.log("✅ Firebase başarıyla başlatıldı.");
    listenAuthState();
  } catch (err) {
    console.error("❌ Firebase başlatma hatası:", err);
  }
}

// ── Auth State Dinleyicisi ────────────────────────────────────────────────────
function listenAuthState() {
  if (!firebaseAuth) return;
  firebaseAuth.onAuthStateChanged((user) => {
    if (user) {
      currentUser = { 
        uid: user.uid, 
        name: user.displayName || user.email, 
        email: user.email, 
        photoURL: user.photoURL || null 
      };
      console.log("🟢 Oturum açıldı:", currentUser.name);
      updateAuthUI(true);
    } else {
      currentUser = null;
      console.log("🔴 Oturum kapalı.");
      updateAuthUI(false);
    }
  });
}

// ── Google ile Giriş ──────────────────────────────────────────────────────────
function signInWithGoogle() {
  if (!firebaseAuth) return;
  const provider = new firebase.auth.GoogleAuthProvider();
  provider.setCustomParameters({ prompt: "select_account" });
  firebaseAuth.signInWithPopup(provider)
    .then((result) => { 
      trackEvent("auth_login", { method: "google" }); 
    })
    .catch((err) => { 
      showAuthError(translateAuthError(err.code)); 
    });
}

// ── Email/Şifre Kayıt ─────────────────────────────────────────────────────────
function registerWithEmail(email, password, displayName) {
  if (!firebaseAuth) return;
  if (!email || !password) { showAuthError("Email ve şifre boş olamaz."); return; }
  if (password.length < 6) { showAuthError("Şifre en az 6 karakter olmalı."); return; }
  
  firebaseAuth.createUserWithEmailAndPassword(email, password)
    .then((r) => r.user.updateProfile({ displayName: displayName || email.split("@")[0] }))
    .then(() => { 
      trackEvent("auth_register", { method: "email" }); 
    })
    .catch((err) => { 
      showAuthError(translateAuthError(err.code)); 
    });
}

// ── Email/Şifre Giriş ─────────────────────────────────────────────────────────
function loginWithEmail(email, password) {
  if (!firebaseAuth) return;
  if (!email || !password) { showAuthError("Email ve şifre boş olamaz."); return; }
  
  firebaseAuth.signInWithEmailAndPassword(email, password)
    .then((r) => { 
      trackEvent("auth_login", { method: "email" }); 
    })
    .catch((err) => { 
      showAuthError(translateAuthError(err.code)); 
    });
}

// ── Çıkış ─────────────────────────────────────────────────────────────────────
function signOut() {
  if (!firebaseAuth) return;
  firebaseAuth.signOut().then(() => { 
    trackEvent("auth_logout", {}); 
  });
}

// ── Şifre Sıfırlama ───────────────────────────────────────────────────────────
function sendPasswordReset(email) {
  if (!firebaseAuth) return;
  if (!email) { showAuthError("Email adresi gerekli."); return; }
  firebaseAuth.sendPasswordResetEmail(email)
    .then(() => { 
      alert("📧 Şifre sıfırlama linki gönderildi: " + email); 
    })
    .catch((err) => { 
      showAuthError(translateAuthError(err.code)); 
    });
}

// ── Analytics Event Tracker ───────────────────────────────────────────────────
function trackEvent(eventName, params = {}) {
  if (analytics) { 
    try { 
      firebase.analytics().logEvent(eventName, params); 
    } catch(e) {} 
  }
  try {
    const log = JSON.parse(localStorage.getItem("osm_analytics") || "[]");
    log.push({ 
      event: eventName, 
      params, 
      uid: currentUser ? currentUser.uid : "anonymous", 
      timestamp: new Date().toISOString() 
    });
    if (log.length > 500) log.splice(0, log.length - 500);
    localStorage.setItem("osm_analytics", JSON.stringify(log));
  } catch(e) {}
}

// ── UI Güncelle ───────────────────────────────────────────────────────────────
function updateAuthUI(isLoggedIn) {
  const loginBtn    = document.getElementById("auth-login-btn");
  const logoutBtn   = document.getElementById("auth-logout-btn");
  const userInfo    = document.getElementById("auth-user-info");
  const userName    = document.getElementById("auth-user-name");
  const authModal   = document.getElementById("auth-modal");
  
  if (!loginBtn) return;
  
  if (isLoggedIn && currentUser) {
    if (loginBtn)  loginBtn.style.display  = "none";
    if (logoutBtn) logoutBtn.style.display = "inline-flex";
    if (userInfo)  userInfo.style.display  = "flex";
    if (userName)  userName.textContent    = currentUser.name;
    if (authModal) authModal.classList.remove("active");
  } else {
    if (loginBtn)  loginBtn.style.display  = "inline-flex";
    if (logoutBtn) logoutBtn.style.display = "none";
    if (userInfo)  userInfo.style.display  = "none";
  }
}

// ── Hata Göster ───────────────────────────────────────────────────────────────
function showAuthError(msg) {
  const errEl = document.getElementById("auth-error-msg");
  if (errEl) {
    errEl.textContent = msg;
    errEl.style.display = "block";
    setTimeout(() => { errEl.style.display = "none"; }, 4000);
  } else { 
    alert("⚠️ " + msg); 
  }
}

// ── Hata Kodları → Türkçe ─────────────────────────────────────────────────────
function translateAuthError(code) {
  const map = {
    "auth/user-not-found":         "Bu email ile kayıtlı kullanıcı bulunamadı.",
    "auth/wrong-password":         "Şifre hatalı. Lütfen tekrar dene.",
    "auth/email-already-in-use":   "Bu email zaten kullanımda.",
    "auth/invalid-email":          "Geçersiz email adresi.",
    "auth/weak-password":          "Şifre çok zayıf (en az 6 karakter).",
    "auth/too-many-requests":      "Çok fazla deneme. Lütfen biraz bekle.",
    "auth/network-request-failed": "İnternet bağlantısı hatası.",
    "auth/popup-closed-by-user":   "Giriş penceresi kapatıldı.",
  };
  return map[code] || "Hata: " + code;
}

// ── Modal Kontrol ─────────────────────────────────────────────────────────────
function openAuthModal(tab = "login") {
  const modal = document.getElementById("auth-modal");
  if (!modal) return;
  modal.classList.add("active");
  const tabs = { login: ["auth-tab-login","auth-form-login"], register: ["auth-tab-register","auth-form-register"] };
  ["login","register"].forEach((t) => {
    document.getElementById(tabs[t][0])?.classList.toggle("active", t === tab);
    document.getElementById(tabs[t][1])?.classList.toggle("active", t === tab);
  });
}

function closeAuthModal() {
  document.getElementById("auth-modal")?.classList.remove("active");
}

// ── DOM Dinleyicileri ─────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  initFirebase();
  document.getElementById("auth-login-btn")     ?.addEventListener("click", () => openAuthModal("login"));
  document.getElementById("auth-logout-btn")    ?.addEventListener("click", signOut);
  document.getElementById("auth-modal-close")   ?.addEventListener("click", closeAuthModal);
  document.getElementById("auth-google-btn")    ?.addEventListener("click", signInWithGoogle);
  document.getElementById("auth-tab-login")     ?.addEventListener("click", () => openAuthModal("login"));
  document.getElementById("auth-tab-register")  ?.addEventListener("click", () => openAuthModal("register"));
  document.getElementById("auth-login-submit")  ?.addEventListener("click", () => {
    loginWithEmail(document.getElementById("auth-email-login")?.value?.trim(), document.getElementById("auth-password-login")?.value);
  });
  document.getElementById("auth-register-submit")?.addEventListener("click", () => {
    registerWithEmail(
      document.getElementById("auth-email-register")?.value?.trim(),
      document.getElementById("auth-password-register")?.value,
      document.getElementById("auth-name-register")?.value?.trim()
    );
  });
  document.getElementById("auth-forgot-btn")?.addEventListener("click", () => {
    sendPasswordReset(document.getElementById("auth-email-login")?.value?.trim());
  });
  document.getElementById("auth-modal")?.addEventListener("click", (e) => {
    if (e.target.id === "auth-modal") closeAuthModal();
  });
});
