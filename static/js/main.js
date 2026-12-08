document.addEventListener('DOMContentLoaded', () => {
    // State
    let currentDocId = null;
    let currentDownloadToken = null;
    let generatedData = null;

    // UI Elements
    const form = document.getElementById('intakeForm');
    const roleBadges = document.querySelectorAll('.role-badge');
    const selectedRoleInput = document.getElementById('role_type');
    const sampleBtn = document.getElementById('btnSampleProfile');
    const submitBtn = document.getElementById('btnGenerate');
    
    const sectionIntake = document.getElementById('sectionIntake');
    const sectionLoading = document.getElementById('sectionLoading');
    const sectionDashboard = document.getElementById('sectionDashboard');
    const loadingText = document.getElementById('loadingText');

    const scoreCircle = document.getElementById('scoreCircle');
    const scoreVal = document.getElementById('scoreVal');
    const missingKeywordsList = document.getElementById('missingKeywordsList');
    const strengthsList = document.getElementById('strengthsList');
    const improvementsList = document.getElementById('improvementsList');

    const previewResume = document.getElementById('previewResume');
    const previewCoverLetter = document.getElementById('previewCoverLetter');
    const watermarkOverlay = document.getElementById('watermarkOverlay');

    const btnPayDownload = document.getElementById('btnPayDownload');
    const btnDirectDownload = document.getElementById('btnDirectDownload');
    const btnWhatsappShare = document.getElementById('btnWhatsappShare');

    const tabResume = document.getElementById('tabResume');
    const tabCoverLetter = document.getElementById('tabCoverLetter');

    const downloadMode = document.body.dataset.downloadMode || 'paid';
    const downloadModeHint = document.getElementById('downloadModeHint');
    if (downloadMode === 'free') {
        btnPayDownload.innerHTML = '<i class="fa-solid fa-download"></i> Download PDF — Free';
        if (downloadModeHint) downloadModeHint.textContent = 'Free testing mode — no payment is collected';
    }

    // 1. Role Badge Selection
    roleBadges.forEach(badge => {
        badge.addEventListener('click', () => {
            roleBadges.forEach(b => b.classList.remove('active'));
            badge.classList.add('active');
            selectedRoleInput.value = badge.dataset.role;
        });
    });

    // 2. Pre-fill Sample Profile ("Try Sample Profile")
    sampleBtn.addEventListener('click', () => {
        document.getElementById('name').value = "Janmejay Kumar Singh";
        document.getElementById('email').value = "janmejay.singh@gmail.com";
        document.getElementById('phone').value = "+91 98765 43210";
        document.getElementById('college').value = "LNCT Bhopal";
        document.getElementById('branch').value = "B.Tech Computer Science";
        document.getElementById('year').value = "2026";
        document.getElementById('skills').value = "Python, FastAPI, JavaScript, React, SQL, Git, REST APIs";
        document.getElementById('project1').value = "AI Resume Builder with Gemini API & Python FastAPI";
        document.getElementById('project2').value = "Campus Event Management Web App with Django & PostgreSQL";
        document.getElementById('internships').value = "Software Engineering Intern at Odyssey Club (2 months)";
        document.getElementById('achievements').value = "Top 10 Finalist in Campus Hackathon 2025, LeetCode 200+ Solved";
        document.getElementById('job_description').value = "We are seeking a proactive Software Engineer Intern proficient in Python, REST APIs, and database fundamentals. Ideal candidates should have strong problem-solving skills, experience building web applications, and familiar with version control (Git).";

        // Select Tech badge
        roleBadges.forEach(b => b.classList.remove('active'));
        const techBadge = document.querySelector('[data-role="Tech"]');
        if (techBadge) techBadge.classList.add('active');
        selectedRoleInput.value = "Tech";

        // Smooth scroll to submit
        submitBtn.scrollIntoView({ behavior: 'smooth' });
    });

    // 3. Submit Form -> Generate Resume Flow
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const formData = new FormData(form);
        const payload = Object.fromEntries(formData.entries());

        // Switch to loading state
        sectionIntake.classList.add('hidden');
        sectionLoading.classList.remove('hidden');

        const loadingSteps = [
            "Parsing student achievements & projects...",
            "Sending data to Google Gemini 1.5 Flash API...",
            "Aligning STAR bullets with Job Description keywords...",
            "Computing ATS Compatibility Score...",
            "Drafting customized 3-paragraph Cover Letter..."
        ];

        let stepIdx = 0;
        const loadingInterval = setInterval(() => {
            stepIdx = (stepIdx + 1) % loadingSteps.length;
            loadingText.textContent = loadingSteps[stepIdx];
        }, 1200);

        try {
            const resp = await fetch('/api/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            clearInterval(loadingInterval);

            if (!resp.ok) {
                const err = await resp.json();
                throw new Error(err.detail || "Failed to generate resume.");
            }

            const data = await resp.json();
            generatedData = data;
            currentDocId = data.doc_id;

            // Render Dashboard
            renderDashboard(data);

            sectionLoading.classList.add('hidden');
            sectionDashboard.classList.remove('hidden');
            window.scrollTo({ top: 0, behavior: 'smooth' });

        } catch (err) {
            clearInterval(loadingInterval);
            alert(`Error: ${err.message}`);
            sectionLoading.classList.add('hidden');
            sectionIntake.classList.remove('hidden');
        }
    });

    // 4. Render Dashboard & Preview
    function renderDashboard(data) {
        const score = data.score.score || 85;
        scoreCircle.style.setProperty('--score-pct', score);
        scoreVal.textContent = score;

        // Render Missing Keywords
        missingKeywordsList.innerHTML = '';
        (data.score.missing_keywords || []).forEach(kw => {
            const span = document.createElement('span');
            span.className = 'tag-pill tag-missing';
            span.textContent = `+ ${kw}`;
            missingKeywordsList.appendChild(span);
        });

        // Render Strengths
        strengthsList.innerHTML = '';
        (data.score.strengths || []).forEach(st => {
            const li = document.createElement('li');
            li.style.marginBottom = '4px';
            li.innerHTML = `✅ ${st}`;
            strengthsList.appendChild(li);
        });

        // Render Improvements
        improvementsList.innerHTML = '';
        (data.score.improvements || []).forEach(tip => {
            const li = document.createElement('li');
            li.style.marginBottom = '4px';
            li.innerHTML = `💡 ${tip}`;
            improvementsList.appendChild(li);
        });

        // Render Resume Preview HTML
        renderResumeHTML(data.resume);

        // Render Cover Letter HTML
        renderCoverLetterHTML(data.cover_letter);
    }

    function renderResumeHTML(res) {
        const c = res.contact_info || {};
        const contactLine = [c.email, c.phone, c.location, c.linkedin, c.github].filter(Boolean).join(' | ');

        let html = `
            <div style="font-family: Arial, sans-serif; color: #1e293b; max-width: 700px; margin: 0 auto; text-align: left;">
                <h2 style="font-size: 22px; color: #0f172a; text-align: center; margin-bottom: 4px; font-weight: bold;">${res.name || 'Candidate Name'}</h2>
                <p style="font-size: 11px; color: #475569; text-align: center; margin-bottom: 12px;">${contactLine}</p>
                <hr style="border: 0; height: 2px; background: #2563eb; margin-bottom: 14px;"/>

                ${res.summary ? `
                <h4 style="font-size: 13px; color: #2563eb; font-weight: bold; margin-bottom: 4px; text-transform: uppercase;">Professional Summary</h4>
                <p style="font-size: 12px; line-height: 1.4; color: #334155; margin-bottom: 12px;">${res.summary}</p>
                ` : ''}

                ${res.education && res.education.length ? `
                <h4 style="font-size: 13px; color: #2563eb; font-weight: bold; margin-bottom: 4px; text-transform: uppercase;">Education</h4>
                <hr style="border: 0; height: 1px; background: #cbd5e1; margin-bottom: 6px;"/>
                ${res.education.map(e => `
                    <div style="display: flex; justify-content: space-between; font-size: 12px; margin-bottom: 6px;">
                        <span><strong>${e.degree}</strong> — ${e.institution}</span>
                        <span style="color: #64748b;">${e.year} ${e.cgpa ? '| CGPA: ' + e.cgpa : ''}</span>
                    </div>
                `).join('')}
                <div style="margin-bottom: 12px;"></div>
                ` : ''}

                ${res.skills ? `
                <h4 style="font-size: 13px; color: #2563eb; font-weight: bold; margin-bottom: 4px; text-transform: uppercase;">Skills & Competencies</h4>
                <hr style="border: 0; height: 1px; background: #cbd5e1; margin-bottom: 6px;"/>
                <p style="font-size: 12px; line-height: 1.5; color: #334155; margin-bottom: 12px;">
                    ${res.skills.technical ? `<strong>Technical:</strong> ${Array.isArray(res.skills.technical) ? res.skills.technical.join(', ') : res.skills.technical}<br/>` : ''}
                    ${res.skills.tools ? `<strong>Tools:</strong> ${Array.isArray(res.skills.tools) ? res.skills.tools.join(', ') : res.skills.tools}<br/>` : ''}
                    ${res.skills.soft_skills ? `<strong>Soft Skills:</strong> ${Array.isArray(res.skills.soft_skills) ? res.skills.soft_skills.join(', ') : res.skills.soft_skills}` : ''}
                </p>
                ` : ''}

                ${res.projects && res.projects.length ? `
                <h4 style="font-size: 13px; color: #2563eb; font-weight: bold; margin-bottom: 4px; text-transform: uppercase;">Key Projects</h4>
                <hr style="border: 0; height: 1px; background: #cbd5e1; margin-bottom: 6px;"/>
                ${res.projects.map(p => `
                    <div style="margin-bottom: 8px;">
                        <div style="font-size: 12px; font-weight: bold; color: #0f172a;">${p.title} <span style="font-weight: normal; font-style: italic; color: #475569;">| ${p.tech_stack || ''}</span></div>
                        <ul style="font-size: 11.5px; margin-left: 16px; margin-top: 3px; color: #334155; line-height: 1.4;">
                            ${(p.bullets || []).map(b => `<li>${b}</li>`).join('')}
                        </ul>
                    </div>
                `).join('')}
                ` : ''}
            </div>
        `;
        previewResume.innerHTML = html;
    }

    function renderCoverLetterHTML(cl) {
        if (!cl) return;
        const text = cl.cover_letter_text || `${cl.salutation}\n\n${cl.body_p1}\n\n${cl.body_p2}\n\n${cl.body_p3}\n\n${cl.sign_off}`;
        previewCoverLetter.innerHTML = `
            <div style="font-family: Arial, sans-serif; color: #1e293b; max-width: 700px; margin: 0 auto; text-align: left; line-height: 1.6; font-size: 13px; white-space: pre-wrap;">
                ${text}
            </div>
        `;
    }

    // 5. Tabs Switcher
    tabResume.addEventListener('click', () => {
        tabResume.classList.add('active');
        tabCoverLetter.classList.remove('active');
        previewResume.classList.remove('hidden');
        previewCoverLetter.classList.add('hidden');
    });

    tabCoverLetter.addEventListener('click', () => {
        tabCoverLetter.classList.add('active');
        tabResume.classList.remove('active');
        previewCoverLetter.classList.remove('hidden');
        previewResume.classList.add('hidden');
    });

    // 6. Razorpay Payment & Download Flow
    btnPayDownload.addEventListener('click', async () => {
        if (!currentDocId) return;

        try {
            btnPayDownload.disabled = true;
            btnPayDownload.textContent = downloadMode === 'free' ? "Preparing download..." : "Initiating Payment...";

            if (downloadMode === 'free') {
                const freeResp = await fetch('/api/create-free-download', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ doc_id: currentDocId })
                });
                const freeData = await freeResp.json();
                if (!freeResp.ok || !freeData.success) throw new Error(freeData.detail || 'Could not prepare download.');
                currentDownloadToken = freeData.download_token;
                watermarkOverlay.classList.add('hidden');
                previewResume.classList.remove('filter', 'blur-sm', 'preview-content-blurred');
                previewCoverLetter.classList.remove('filter', 'blur-sm', 'preview-content-blurred');
                btnPayDownload.classList.add('hidden');
                btnDirectDownload.classList.remove('hidden');
                triggerPdfDownload();
                return;
            }

            const orderResp = await fetch('/api/create-order', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ doc_id: currentDocId })
            });

            const orderData = await orderResp.json();

            if (!orderData.success) {
                throw new Error("Failed to create payment order.");
            }

            // Check if Razorpay SDK script is loaded
            if (typeof Razorpay !== 'undefined' && !orderData.is_simulated) {
                const options = {
                    key: orderData.key_id,
                    amount: orderData.amount,
                    currency: orderData.currency,
                    name: "ResumeForge AI",
                    description: "ATS Resume & Cover Letter PDF Download",
                    order_id: orderData.order_id,
                    handler: async function (response) {
                        verifyAndDownload(response.razorpay_order_id, response.razorpay_payment_id, response.razorpay_signature);
                    },
                    prefill: {
                        name: document.getElementById('name').value,
                        email: document.getElementById('email').value,
                        contact: document.getElementById('phone').value
                    },
                    theme: { color: "#6366f1" }
                };
                const rzp = new Razorpay(options);
                rzp.open();
                btnPayDownload.disabled = false;
                btnPayDownload.textContent = "Unlock & Download PDF — ₹49";
            } else {
                // Instant Simulated Test Payment Mode (Fallback for immediate testing)
                console.log("Simulating Razorpay Test Payment Mode...");
                setTimeout(() => {
                    const simPaymentId = "pay_sim_" + Math.random().toString(36).substring(2, 12);
                    const simSignature = "sig_sim_" + Math.random().toString(36).substring(2, 12);
                    verifyAndDownload(orderData.order_id, simPaymentId, simSignature);
                }, 800);
            }

        } catch (err) {
            alert(`Payment Error: ${err.message}`);
            btnPayDownload.disabled = false;
            btnPayDownload.textContent = "Unlock & Download PDF — ₹49";
        }
    });

    async function verifyAndDownload(orderId, paymentId, signature) {
        try {
            const resp = await fetch('/api/verify-payment', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    doc_id: currentDocId,
                    razorpay_order_id: orderId,
                    razorpay_payment_id: paymentId,
                    razorpay_signature: signature
                })
            });

            const data = await resp.json();

            if (data.success) {
                currentDownloadToken = data.download_token;

                // Unblur preview & hide watermark overlay
                watermarkOverlay.classList.add('hidden');
                previewResume.classList.remove('filter', 'blur-sm', 'preview-content-blurred');
                previewCoverLetter.classList.remove('filter', 'blur-sm', 'preview-content-blurred');

                btnPayDownload.classList.add('hidden');
                btnDirectDownload.classList.remove('hidden');

                // Trigger direct PDF download
                triggerPdfDownload();
            } else {
                alert("Payment verification failed.");
            }
        } catch (err) {
            alert(`Verification Error: ${err.message}`);
        } finally {
            btnPayDownload.disabled = false;
            btnPayDownload.textContent = "Unlock & Download PDF — ₹49";
        }
    }

    function triggerPdfDownload() {
        if (!currentDocId) return;
        const downloadUrl = `/api/download-pdf/${currentDocId}?token=${currentDownloadToken || ''}`;
        window.location.href = downloadUrl;
    }

    btnDirectDownload.addEventListener('click', triggerPdfDownload);

    // 7. WhatsApp Share Link
    btnWhatsappShare.addEventListener('click', () => {
        const text = encodeURIComponent("I just created an ATS-optimized internship resume in 60 seconds with ResumeForge AI for ₹49! Try it out here: https://resumeforge-ai.onrender.com");
        window.open(`https://api.whatsapp.com/send?text=${text}`, '_blank');
    });
});
