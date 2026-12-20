// App Configuration & Global State
const API_BASE = '/api/v1';

const state = {
  activeTab: 'upload',
  candidates: [],
  resumes: [],
  currentCandidate: null,
  currentResume: null,
  // Active Assessment State
  currentAssessment: null,
  currentQuestion: null,
  isSubmittingAnswer: false,
};

// DOM Elements
const elements = {
  tabs: document.querySelectorAll('.menu-item'),
  views: document.querySelectorAll('.tab-view'),
  pageTitle: document.getElementById('page-title'),
  
  // Upload elements
  dropZone: document.getElementById('drop-zone'),
  fileInput: document.getElementById('file-input'),
  uploadProgressContainer: document.getElementById('upload-progress-container'),
  uploadProgressBar: document.getElementById('upload-progress-bar'),
  uploadPercentage: document.getElementById('upload-percentage'),
  uploadFilename: document.getElementById('upload-filename'),
  uploadStatusText: document.getElementById('upload-status-text'),
  parsedDataCard: document.getElementById('parsed-data-card'),
  btnStartAssessFromUpload: document.getElementById('btn-start-assess-from-upload'),
  
  // Extracted Profile Fields
  candidateAvatarInitials: document.getElementById('candidate-avatar-initials'),
  profileName: document.getElementById('profile-name'),
  profileHeadline: document.getElementById('profile-headline'),
  profileEmail: document.getElementById('profile-email'),
  profilePhone: document.getElementById('profile-phone'),
  profileLocation: document.getElementById('profile-location'),
  profileId: document.getElementById('profile-id'),
  missingFieldsList: document.getElementById('missing-fields-list'),
  
  // Profile resume sub-tabs
  resumeTabs: document.querySelectorAll('.r-tab'),
  resumeContents: document.querySelectorAll('.r-content-pane'),
  skillsRendered: document.getElementById('skills-rendered'),
  experienceRendered: document.getElementById('experience-rendered'),
  projectsRendered: document.getElementById('projects-rendered'),
  educationRendered: document.getElementById('education-rendered'),
  
  // Candidates Database Elements
  candidatesTableBody: document.getElementById('candidates-table-body'),
  btnRefreshCandidates: document.getElementById('btn-refresh-candidates'),
  
  // Interview Setup Form
  interviewSetupForm: document.getElementById('interview-setup-form'),
  assessCandidateSelect: document.getElementById('assess-candidate-select'),
  assessJobTitle: document.getElementById('assess-job-title'),
  assessJobDescription: document.getElementById('assess-job-description'),
  btnStartInterview: document.getElementById('btn-start-interview'),
  
  // Active Interview Elements
  interviewSetupPane: document.getElementById('interview-setup-pane'),
  interviewActivePane: document.getElementById('interview-active-pane'),
  evaluationFeedbackPane: document.getElementById('evaluation-feedback-pane'),
  assessmentResultPane: document.getElementById('assessment-result-pane'),
  activeCandidateName: document.getElementById('active-candidate-name'),
  activeJobTitle: document.getElementById('active-job-title'),
  activeAssessmentStatus: document.getElementById('active-assessment-status'),
  chatMessagesContainer: document.getElementById('chat-messages-container'),
  chatAnswerInput: document.getElementById('chat-answer-input'),
  btnSubmitAnswer: document.getElementById('btn-submit-answer'),
  charCounter: document.getElementById('char-counter'),
  nextQuestionWrapper: document.getElementById('next-question-wrapper'),
  btnNextQuestion: document.getElementById('btn-next-question'),
  finishAssessmentWrapper: document.getElementById('finish-assessment-wrapper'),
  btnFinishAssessment: document.getElementById('btn-finish-assessment'),
  btnCloseResults: document.getElementById('btn-close-results'),
  
  // Real-Time Evaluation Metrics
  mAccuracyScore: document.getElementById('m-accuracy-score'),
  mAccuracyBar: document.getElementById('m-accuracy-bar'),
  mAccuracyFeedback: document.getElementById('m-accuracy-feedback'),
  mRelevanceScore: document.getElementById('m-relevance-score'),
  mRelevanceBar: document.getElementById('m-relevance-bar'),
  mRelevanceFeedback: document.getElementById('m-relevance-feedback'),
  mTechnicalScore: document.getElementById('m-technical-score'),
  mTechnicalBar: document.getElementById('m-technical-bar'),
  mTechnicalFeedback: document.getElementById('m-technical-feedback'),
  mReasoningScore: document.getElementById('m-reasoning-score'),
  mReasoningBar: document.getElementById('m-reasoning-bar'),
  mReasoningFeedback: document.getElementById('m-reasoning-feedback'),
  mCompletenessScore: document.getElementById('m-completeness-score'),
  mCompletenessBar: document.getElementById('m-completeness-bar'),
  mCompletenessFeedback: document.getElementById('m-completeness-feedback'),

  // Assessment Results Pane Elements
  rFinalScore: document.getElementById('r-final-score'),
  rAssessmentStatus: document.getElementById('r-assessment-status'),
  radialProgressFill: document.getElementById('radial-progress-fill'),
  rSummary: document.getElementById('r-summary'),
  rbAccuracy: document.getElementById('rb-accuracy'),
  rbAccuracyVal: document.getElementById('rb-accuracy-val'),
  rbRelevance: document.getElementById('rb-relevance'),
  rbRelevanceVal: document.getElementById('rb-relevance-val'),
  rbTechnical: document.getElementById('rb-technical'),
  rbTechnicalVal: document.getElementById('rb-technical-val'),
  rbReasoning: document.getElementById('rb-reasoning'),
  rbReasoningVal: document.getElementById('rb-reasoning-val'),
  rbCompleteness: document.getElementById('rb-completeness'),
  rbCompletenessVal: document.getElementById('rb-completeness-val'),
  evaluationsAccordion: document.getElementById('evaluations-accordion'),

  // Semantic Ranker
  rankingQueryForm: document.getElementById('ranking-query-form'),
  rankJobTitle: document.getElementById('rank-job-title'),
  rankJobDescription: document.getElementById('rank-job-description'),
  rankingResultsList: document.getElementById('ranking-results-list'),
  btnRunRanking: document.getElementById('btn-run-ranking'),
};

// Initialize Application
document.addEventListener('DOMContentLoaded', () => {
  setupTabs();
  setupDragAndDrop();
  setupUploadInteractions();
  setupResumeSubTabs();
  setupCandidatesDb();
  setupAssessmentFlow();
  setupRankingFlow();
  loadInitialData();
});

// Load Initial Data (Candidates list & Resumes list)
async function loadInitialData() {
  await Promise.all([
    fetchCandidates(),
    fetchResumes()
  ]);
  populateCandidateSelects();
}

// Tab Switching logic
function setupTabs() {
  elements.tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const targetView = tab.getAttribute('data-tab');
      switchTab(targetView);
    });
  });
}

function switchTab(viewId) {
  state.activeTab = viewId;
  
  // Update Sidebar
  elements.tabs.forEach(t => {
    if (t.getAttribute('data-tab') === viewId) {
      t.classList.add('active');
    } else {
      t.classList.remove('active');
    }
  });

  // Update View visibility
  elements.views.forEach(view => {
    if (view.id === `view-${viewId}`) {
      view.classList.add('active');
    } else {
      view.classList.remove('active');
    }
  });

  // Update Page Title
  const titles = {
    'upload': 'Upload Resume Hub',
    'candidates': 'Candidate Directory',
    'interview': 'AI Assessment Studio',
    'ranking': 'Semantic Ranker'
  };
  elements.pageTitle.textContent = titles[viewId] || 'ResumeIQ Dashboard';

  // Perform any views-specific refreshes
  if (viewId === 'candidates') {
    fetchCandidates();
  }
}

// Drag & Drop File Upload handler
function setupDragAndDrop() {
  const dropZone = elements.dropZone;
  
  dropZone.addEventListener('click', () => {
    elements.fileInput.click();
  });
  
  elements.fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
      handleFileUpload(e.target.files[0]);
    }
  });

  dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('active');
  });

  ['dragleave', 'dragend'].forEach(type => {
    dropZone.addEventListener(type, () => {
      dropZone.classList.remove('active');
    });
  });

  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('active');
    if (e.dataTransfer.files.length > 0) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  });
}

async function handleFileUpload(file) {
  if (file.type !== 'application/pdf') {
    alert('Please upload a PDF document.');
    return;
  }

  // Show Progress
  elements.uploadProgressContainer.classList.remove('hidden');
  elements.uploadFilename.textContent = file.name;
  elements.uploadProgressBar.style.width = '0%';
  elements.uploadPercentage.textContent = '0%';
  elements.uploadStatusText.textContent = 'Uploading resume PDF...';

  const formData = new FormData();
  formData.append('file', file);

  try {
    // Fake upload progress simulation (since fetch doesn't natively support progress tracking without XHR)
    let progress = 10;
    const progressInterval = setInterval(() => {
      if (progress < 90) {
        progress += 8;
        elements.uploadProgressBar.style.width = `${progress}%`;
        elements.uploadPercentage.textContent = `${progress}%`;
        if (progress > 50) elements.uploadStatusText.textContent = 'Analyzing and extracting structured details using AI...';
      }
    }, 400);

    const response = await fetch(`${API_BASE}/resumes/upload`, {
      method: 'POST',
      body: formData
    });

    clearInterval(progressInterval);

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'Failed to upload/parse resume.');
    }

    const data = await response.json();
    
    // Complete progress
    elements.uploadProgressBar.style.width = '100%';
    elements.uploadPercentage.textContent = '100%';
    elements.uploadStatusText.textContent = 'Successfully processed and indexed candidate!';

    // Refresh database dropdowns and tables
    await loadInitialData();

    // Render candidate profile details
    displayParsedProfile(data);

  } catch (error) {
    console.error(error);
    elements.uploadStatusText.textContent = `Error: ${error.message}`;
    elements.uploadProgressBar.style.width = '0%';
    elements.uploadPercentage.textContent = 'Failed';
  }
}

// Display extracted resume contents in profile viewer
function displayParsedProfile(uploadData) {
  state.currentCandidate = uploadData.candidate_id;
  state.currentResume = uploadData.resume_id;

  const profile = uploadData.parsed_data;
  const info = profile.candidate_info || {};
  
  // Set Initials
  const name = info.name || 'Anonymous';
  const initials = name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();
  elements.candidateAvatarInitials.textContent = initials;
  
  elements.profileName.textContent = name;
  elements.profileHeadline.textContent = info.headline || 'Software Professional';
  elements.profileEmail.textContent = info.email || '-';
  elements.profilePhone.textContent = info.phone || '-';
  elements.profileLocation.textContent = info.location || '-';
  elements.profileId.textContent = uploadData.candidate_id;
  
  // Render missing fields
  elements.missingFieldsList.innerHTML = '';
  if (uploadData.missing_fields && uploadData.missing_fields.length > 0) {
    uploadData.missing_fields.forEach(field => {
      const span = document.createElement('span');
      span.className = 'tag';
      span.textContent = `Missing ${field}`;
      elements.missingFieldsList.appendChild(span);
    });
  } else {
    const span = document.createElement('span');
    span.className = 'tag tag-empty';
    span.textContent = 'No missing fields! Resume is complete.';
    elements.missingFieldsList.appendChild(span);
  }

  // Render Resume Sections
  renderSkills(profile.skills);
  renderExperience(profile.experience);
  renderProjects(profile.projects);
  renderEducation(profile.education);

  // Show Card
  elements.parsedDataCard.classList.remove('hidden');
}

function renderSkills(skills = []) {
  elements.skillsRendered.innerHTML = '';
  if (skills.length === 0) {
    elements.skillsRendered.innerHTML = '<span class="dim-text text-sm">No skills extracted.</span>';
    return;
  }
  skills.forEach(skill => {
    const span = document.createElement('span');
    span.className = 'tag-skill';
    span.textContent = skill.name + (skill.level ? ` (${skill.level})` : '');
    elements.skillsRendered.appendChild(span);
  });
}

function renderExperience(experience = []) {
  elements.experienceRendered.innerHTML = '';
  if (experience.length === 0) {
    elements.experienceRendered.innerHTML = '<div class="dim-text text-sm">No experience details.</div>';
    return;
  }
  experience.forEach(exp => {
    const item = document.createElement('div');
    item.className = 'timeline-item';
    item.innerHTML = `
      <div class="timeline-title">${exp.title || 'Role'}</div>
      <div class="timeline-subtitle">${exp.company || 'Company'} | ${exp.start_date || ''} - ${exp.end_date || 'Present'}</div>
      <div class="timeline-desc">${exp.description || ''}</div>
    `;
    elements.experienceRendered.appendChild(item);
  });
}

function renderProjects(projects = []) {
  elements.projectsRendered.innerHTML = '';
  if (projects.length === 0) {
    elements.projectsRendered.innerHTML = '<div class="dim-text text-sm">No projects details.</div>';
    return;
  }
  projects.forEach(proj => {
    const item = document.createElement('div');
    item.className = 'timeline-item';
    item.innerHTML = `
      <div class="timeline-title">${proj.name || 'Project'}</div>
      <div class="timeline-subtitle">${proj.url ? `<a href="${proj.url}" target="_blank" class="accent-text">${proj.url}</a>` : ''}</div>
      <div class="timeline-desc">${proj.description || ''}</div>
    `;
    elements.projectsRendered.appendChild(item);
  });
}

function renderEducation(education = []) {
  elements.educationRendered.innerHTML = '';
  if (education.length === 0) {
    elements.educationRendered.innerHTML = '<div class="dim-text text-sm">No education details.</div>';
    return;
  }
  education.forEach(edu => {
    const item = document.createElement('div');
    item.className = 'timeline-item';
    item.innerHTML = `
      <div class="timeline-title">${edu.degree || 'Degree'} ${edu.field ? `in ${edu.field}` : ''}</div>
      <div class="timeline-subtitle">${edu.institution || ''} | ${edu.start_date || ''} - ${edu.end_date || ''}</div>
      ${edu.gpa ? `<div class="timeline-desc">GPA: ${edu.gpa}</div>` : ''}
    `;
    elements.educationRendered.appendChild(item);
  });
}

function setupUploadInteractions() {
  elements.btnStartAssessFromUpload.addEventListener('click', () => {
    if (state.currentCandidate) {
      switchTab('interview');
      elements.assessCandidateSelect.value = state.currentCandidate;
    }
  });
}

// Resume Details Section Sub-tabs switcher
function setupResumeSubTabs() {
  elements.resumeTabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const targetPane = tab.getAttribute('data-rtab');
      
      elements.resumeTabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      
      elements.resumeContents.forEach(pane => {
        if (pane.id === `rtab-${targetPane}`) {
          pane.classList.add('active');
        } else {
          pane.classList.remove('active');
        }
      });
    });
  });
}

// Candidate Database Operations
function setupCandidatesDb() {
  elements.btnRefreshCandidates.addEventListener('click', fetchCandidates);
}

async function fetchCandidates() {
  try {
    const response = await fetch(`${API_BASE}/candidates`);
    if (!response.ok) throw new Error('Failed to fetch candidates.');
    const list = await response.json();
    state.candidates = list;
    renderCandidatesTable(list);
  } catch (error) {
    console.error(error);
  }
}

async function fetchResumes() {
  try {
    const response = await fetch(`${API_BASE}/resumes`);
    if (!response.ok) throw new Error('Failed to fetch resumes.');
    state.resumes = await response.json();
  } catch (error) {
    console.error(error);
  }
}

function renderCandidatesTable(candidates) {
  elements.candidatesTableBody.innerHTML = '';
  if (candidates.length === 0) {
    elements.candidatesTableBody.innerHTML = `
      <tr>
        <td colspan="6" class="text-center dim-text">No candidates processed yet. Upload a resume to get started.</td>
      </tr>
    `;
    return;
  }

  candidates.forEach(cand => {
    const tr = document.createElement('tr');
    
    // Format Created Date
    const createdDate = new Date(cand.created_at).toLocaleDateString(undefined, {
      year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
    });

    tr.innerHTML = `
      <td><strong>${cand.name || 'Anonymous'}</strong></td>
      <td><span class="dim-text">${cand.headline || 'Software Professional'}</span></td>
      <td>${cand.email || '-'}</td>
      <td>${cand.location || '-'}</td>
      <td><span class="text-sm dim-text">${createdDate}</span></td>
      <td>
        <button class="btn btn-secondary btn-sm" onclick="startInterviewForCandidate('${cand.id}')">Assess</button>
      </td>
    `;
    elements.candidatesTableBody.appendChild(tr);
  });
}

window.startInterviewForCandidate = function(candidateId) {
  switchTab('interview');
  elements.assessCandidateSelect.value = candidateId;
};

function populateCandidateSelects() {
  elements.assessCandidateSelect.innerHTML = '<option value="" disabled selected>Choose a candidate...</option>';
  state.candidates.forEach(c => {
    const opt = document.createElement('option');
    opt.value = c.id;
    opt.textContent = `${c.name || 'Anonymous'} (${c.headline || 'No headline'})`;
    elements.assessCandidateSelect.appendChild(opt);
  });
}

// AI Interview Studio Flow
function setupAssessmentFlow() {
  // Input validations & counter
  elements.chatAnswerInput.addEventListener('input', (e) => {
    const len = e.target.value.length;
    elements.charCounter.textContent = `${len} / 20000 characters`;
    elements.btnSubmitAnswer.disabled = len === 0 || state.isSubmittingAnswer;
  });

  // Start Assessment Form Submission
  elements.interviewSetupForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const candidateId = elements.assessCandidateSelect.value;
    // Find matching resume
    const candidateResume = state.resumes.find(r => r.candidate_id === candidateId);
    if (!candidateResume) {
      alert('Could not find an uploaded resume for this candidate. Please upload a resume first.');
      return;
    }

    const jobTitle = elements.assessJobTitle.value;
    const jobDescription = elements.assessJobDescription.value;
    
    // Collect question types
    const questionTypes = [];
    const checkedBoxes = elements.interviewSetupForm.querySelectorAll('input[name="qtypes"]:checked');
    checkedBoxes.forEach(box => {
      questionTypes.push(box.value);
    });

    if (questionTypes.length === 0) {
      alert('Please check at least one question type for the plan.');
      return;
    }

    // Toggle button state to loading
    elements.btnStartInterview.disabled = true;
    elements.btnStartInterview.textContent = 'Compiling resume RAG database and generating initial question...';

    try {
      const response = await fetch(`${API_BASE}/assessments`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          candidate_id: candidateId,
          resume_id: candidateResume.id,
          job_title: jobTitle,
          job_description: jobDescription,
          question_types: questionTypes
        })
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || 'Failed to initialize assessment.');
      }

      const session = await response.json();
      state.currentAssessment = session.assessment;
      state.currentQuestion = session.first_question;

      // Enter active assessment mode
      enterActiveInterviewMode(session);

    } catch (err) {
      alert(`Error initializing assessment: ${err.message}`);
      console.error(err);
    } finally {
      elements.btnStartInterview.disabled = false;
      elements.btnStartInterview.textContent = 'Launch AI Assessment Studio';
    }
  });

  // Submit Answer Action
  elements.btnSubmitAnswer.addEventListener('click', submitAnswer);

  // Next Question Action
  elements.btnNextQuestion.addEventListener('click', loadNextQuestion);

  // Finish and View Results Action
  elements.btnFinishAssessment.addEventListener('click', showAssessmentResults);

  // Close results scorecard
  elements.btnCloseResults.addEventListener('click', () => {
    elements.assessmentResultPane.classList.add('hidden');
    elements.interviewSetupPane.classList.remove('hidden');
  });
}

function enterActiveInterviewMode(session) {
  // Hide setup & results, show active screens
  elements.interviewSetupPane.classList.add('hidden');
  elements.assessmentResultPane.classList.add('hidden');
  elements.interviewActivePane.classList.remove('hidden');
  elements.evaluationFeedbackPane.classList.remove('hidden');

  // Set titles
  const candidate = state.candidates.find(c => c.id === session.assessment.candidate_id);
  elements.activeCandidateName.textContent = `Assessment: ${candidate ? candidate.name : 'Anonymous'}`;
  elements.activeJobTitle.textContent = session.assessment.job_title || 'Software Professional';
  elements.activeAssessmentStatus.textContent = session.assessment.status;
  elements.activeAssessmentStatus.className = `assessment-status-badge active`;

  // Clear messages
  elements.chatMessagesContainer.innerHTML = '';
  
  // Render first AI question
  renderChatMessage('ai', session.first_question.text);

  // Reset metrics pane
  resetMetricsSliders();

  // Reset Text input
  elements.chatAnswerInput.value = '';
  elements.btnSubmitAnswer.disabled = true;
  elements.charCounter.textContent = '0 / 20000 characters';
  
  elements.nextQuestionWrapper.classList.add('hidden');
  elements.finishAssessmentWrapper.classList.add('hidden');
}

function renderChatMessage(sender, text) {
  const msg = document.createElement('div');
  msg.className = `chat-msg ${sender}`;
  msg.textContent = text;
  elements.chatMessagesContainer.appendChild(msg);
  elements.chatMessagesContainer.scrollTop = elements.chatMessagesContainer.scrollHeight;
}

function resetMetricsSliders() {
  const progressBars = [
    elements.mAccuracyBar, elements.mRelevanceBar,
    elements.mTechnicalBar, elements.mReasoningBar,
    elements.mCompletenessBar
  ];
  const scoreLabels = [
    elements.mAccuracyScore, elements.mRelevanceScore,
    elements.mTechnicalScore, elements.mReasoningScore,
    elements.mCompletenessScore
  ];
  const feedbacks = [
    elements.mAccuracyFeedback, elements.mRelevanceFeedback,
    elements.mTechnicalFeedback, elements.mReasoningFeedback,
    elements.mCompletenessFeedback
  ];

  progressBars.forEach(bar => bar.style.width = '0%');
  scoreLabels.forEach(lbl => lbl.textContent = '--');
  feedbacks.forEach(f => f.textContent = 'Awaiting evaluation...');
}

async function submitAnswer() {
  const answerText = elements.chatAnswerInput.value.trim();
  if (!answerText) return;

  state.isSubmittingAnswer = true;
  elements.btnSubmitAnswer.disabled = true;
  elements.btnSubmitAnswer.textContent = 'Evaluating...';
  
  // Render candidate message
  renderChatMessage('candidate', answerText);

  try {
    const response = await fetch(`${API_BASE}/assessments/${state.currentAssessment.id}/answers`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question_id: state.currentQuestion.id,
        text: answerText
      })
    });

    if (!response.ok) {
      throw new Error('Could not submit answer.');
    }

    const report = await response.json();
    
    // Update live metrics dashboard
    updateLiveMetrics(report.evaluations);

    // Call API next-question checker to see if we have more questions in flow
    checkNextQuestionAvailability();

  } catch (err) {
    alert(`Error submitting answer: ${err.message}`);
    console.error(err);
    elements.btnSubmitAnswer.disabled = false;
    elements.btnSubmitAnswer.textContent = 'Submit Answer';
  } finally {
    state.isSubmittingAnswer = false;
    elements.chatAnswerInput.value = '';
    elements.charCounter.textContent = '0 / 20000 characters';
  }
}

function updateLiveMetrics(evaluations = []) {
  evaluations.forEach(ev => {
    const metric = ev.metric.toLowerCase();
    const pct = Math.round(ev.score * 10); // scale 1-10 to 10-100
    
    if (metric === 'accuracy') {
      elements.mAccuracyScore.textContent = ev.score.toFixed(1);
      elements.mAccuracyBar.style.width = `${pct}%`;
      elements.mAccuracyFeedback.textContent = ev.feedback || 'Looks good!';
    } else if (metric === 'relevance') {
      elements.mRelevanceScore.textContent = ev.score.toFixed(1);
      elements.mRelevanceBar.style.width = `${pct}%`;
      elements.mRelevanceFeedback.textContent = ev.feedback || 'Relevant response.';
    } else if (metric === 'technical') {
      elements.mTechnicalScore.textContent = ev.score.toFixed(1);
      elements.mTechnicalBar.style.width = `${pct}%`;
      elements.mTechnicalFeedback.textContent = ev.feedback || 'Sufficient technical depth.';
    } else if (metric === 'reasoning') {
      elements.mReasoningScore.textContent = ev.score.toFixed(1);
      elements.mReasoningBar.style.width = `${pct}%`;
      elements.mReasoningFeedback.textContent = ev.feedback || 'Solid logical flow.';
    } else if (metric === 'completeness') {
      elements.mCompletenessScore.textContent = ev.score.toFixed(1);
      elements.mCompletenessBar.style.width = `${pct}%`;
      elements.mCompletenessFeedback.textContent = ev.feedback || 'Addressed all aspects.';
    }
  });
}

async function checkNextQuestionAvailability() {
  try {
    const response = await fetch(`${API_BASE}/assessments/${state.currentAssessment.id}/next-question`, {
      method: 'POST'
    });
    
    if (!response.ok) throw new Error('Could not check next question status.');

    const statusObj = await response.json();
    
    if (statusObj.has_more && statusObj.question) {
      // Store next question reference
      state.currentQuestion = statusObj.question;
      elements.nextQuestionWrapper.classList.remove('hidden');
    } else {
      // Complete!
      elements.finishAssessmentWrapper.classList.remove('hidden');
      elements.activeAssessmentStatus.textContent = 'COMPLETED';
      elements.activeAssessmentStatus.className = 'assessment-status-badge';
    }

  } catch (err) {
    console.error(err);
  }
}

async function loadNextQuestion() {
  elements.nextQuestionWrapper.classList.add('hidden');
  
  if (state.currentQuestion) {
    // Render the question
    renderChatMessage('ai', state.currentQuestion.text);
    resetMetricsSliders();
    
    elements.btnSubmitAnswer.disabled = true;
    elements.btnSubmitAnswer.textContent = 'Submit Answer';
  }
}

async function showAssessmentResults() {
  try {
    const response = await fetch(`${API_BASE}/assessments/${state.currentAssessment.id}/result`);
    if (!response.ok) throw new Error('Failed to retrieve final report scorecard.');
    
    const results = await response.json();
    displayResultScorecard(results);

  } catch (err) {
    alert(`Error fetching scorecard: ${err.message}`);
    console.error(err);
  }
}

function displayResultScorecard(results) {
  // Hide active, show score
  elements.interviewActivePane.classList.add('hidden');
  elements.evaluationFeedbackPane.classList.add('hidden');
  elements.assessmentResultPane.classList.remove('hidden');

  elements.rFinalScore.textContent = results.final_score.toFixed(1);
  elements.rAssessmentStatus.textContent = results.status.toUpperCase();
  elements.rSummary.textContent = results.summary || 'Summary not generated.';

  // Update Radial SVGs Progress Bar (radius is 45, perimeter is 282.7)
  const offset = 283 - (results.final_score / 10) * 283;
  elements.radialProgressFill.style.strokeDashoffset = offset;

  // Add Gradient tag dynamic color support to radial circle
  if (!document.getElementById('radial-grad')) {
    const svg = document.querySelector('.radial-progress-svg');
    const defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
    defs.innerHTML = `
      <linearGradient id="radial-grad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#8b5cf6" />
        <stop offset="100%" stop-color="#10b981" />
      </linearGradient>
    `;
    svg.appendChild(defs);
  }

  // Update Breakdown bar widths
  const getScore = (metric) => results.metrics[metric] || 0;
  
  elements.rbAccuracy.style.width = `${getScore('accuracy') * 10}%`;
  elements.rbAccuracyVal.textContent = getScore('accuracy').toFixed(1);
  
  elements.rbRelevance.style.width = `${getScore('relevance') * 10}%`;
  elements.rbRelevanceVal.textContent = getScore('relevance').toFixed(1);
  
  elements.rbTechnical.style.width = `${getScore('technical') * 10}%`;
  elements.rbTechnicalVal.textContent = getScore('technical').toFixed(1);
  
  elements.rbReasoning.style.width = `${getScore('reasoning') * 10}%`;
  elements.rbReasoningVal.textContent = getScore('reasoning').toFixed(1);
  
  elements.rbCompleteness.style.width = `${getScore('completeness') * 10}%`;
  elements.rbCompletenessVal.textContent = getScore('completeness').toFixed(1);

  // Render full Evaluations Accordion list
  elements.evaluationsAccordion.innerHTML = '';
  
  // Group evaluations by question_id or display list
  const evals = results.evaluations || [];
  
  // Group by question / response
  const questionsMap = {};
  evals.forEach(ev => {
    if (!ev.question_id) return;
    if (!questionsMap[ev.question_id]) {
      questionsMap[ev.question_id] = {
        question_id: ev.question_id,
        metrics: [],
        created_at: ev.created_at
      };
    }
    questionsMap[ev.question_id].metrics.push(ev);
  });

  const sortedQuestions = Object.values(questionsMap).sort((a,b) => new Date(a.created_at) - new Date(b.created_at));

  if (sortedQuestions.length === 0) {
    elements.evaluationsAccordion.innerHTML = '<div class="dim-text text-sm">No evaluated question logs available.</div>';
    return;
  }

  sortedQuestions.forEach((q, idx) => {
    const accItem = document.createElement('div');
    accItem.className = 'acc-item';
    
    // Compute average score for this question
    const sum = q.metrics.reduce((acc, m) => acc + m.score, 0);
    const avg = q.metrics.length > 0 ? (sum / q.metrics.length) : 0;
    
    accItem.innerHTML = `
      <div class="acc-header" onclick="toggleAccordion(this)">
        <span class="acc-title-text">Phase ${idx + 1} Question (Average Score: ${avg.toFixed(1)}/10)</span>
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"/></svg>
      </div>
      <div class="acc-body">
        <div class="metrics-eval-list" style="display: flex; flex-direction: column; gap: 16px;">
          ${q.metrics.map(m => `
            <div>
              <div style="display: flex; justify-content: space-between; font-size: 0.85rem; font-weight:600; margin-bottom: 4px;">
                <span style="text-transform: uppercase;">${m.metric}</span>
                <span class="accent-text">${m.score.toFixed(1)}/10</span>
              </div>
              <p style="font-size: 0.9rem; margin-bottom: 4px;">${m.feedback || ''}</p>
              ${m.explanation ? `<p style="font-size: 0.8rem; color: var(--text-muted); font-style: italic;">Why: ${m.explanation}</p>` : ''}
            </div>
          `).join('<hr style="border-color: rgba(255,255,255,0.05); margin: 8px 0;">')}
        </div>
      </div>
    `;
    elements.evaluationsAccordion.appendChild(accItem);
  });
}

window.toggleAccordion = function(headerElement) {
  const body = headerElement.nextElementSibling;
  body.classList.toggle('open');
  const svg = headerElement.querySelector('svg');
  if (body.classList.contains('open')) {
    svg.style.transform = 'rotate(180deg)';
  } else {
    svg.style.transform = 'none';
  }
};

// Semantic Ranking Leaderboard Flow
function setupRankingFlow() {
  elements.rankingQueryForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const jobTitle = elements.rankJobTitle.value;
    const jobDescription = elements.rankJobDescription.value;

    elements.btnRunRanking.disabled = true;
    elements.btnRunRanking.textContent = 'Computing vector similarity & retrieving candidate metrics...';
    
    elements.rankingResultsList.innerHTML = `
      <div class="text-center py-8">
        <div class="dim-text">Retrieving matching candidate scores from Qdrant vector storage...</div>
      </div>
    `;

    try {
      const response = await fetch(`${API_BASE}/ranking`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          job_title: jobTitle,
          job_description: jobDescription
        })
      });

      if (!response.ok) {
        throw new Error('Failed to run semantic candidate ranking.');
      }

      const results = await response.json();
      renderRankingResults(results.ranking);

    } catch (err) {
      alert(`Error during ranking: ${err.message}`);
      console.error(err);
      elements.rankingResultsList.innerHTML = `<div class="text-center dim-text text-sm color-crimson">Error: ${err.message}</div>`;
    } finally {
      elements.btnRunRanking.disabled = false;
      elements.btnRunRanking.textContent = 'Perform Semantic Query & Fit Score Matching';
    }
  });
}

function renderRankingResults(ranking = []) {
  elements.rankingResultsList.innerHTML = '';
  if (ranking.length === 0) {
    elements.rankingResultsList.innerHTML = `
      <div class="no-results dim-text text-center">
        No candidate matches found in vector collection database.
      </div>
    `;
    return;
  }

  ranking.forEach((cand, idx) => {
    const card = document.createElement('div');
    card.className = 'ranked-card';
    
    const simPercent = Math.round(cand.similarity * 100);
    const hasScore = cand.score > 0;
    
    card.innerHTML = `
      <div class="ranked-card-header">
        <div class="ranked-name-block">
          <h3>#${idx + 1} - ${cand.candidate_name || 'Anonymous'}</h3>
          <p class="dim-text text-sm">${cand.summary || 'Cognitive fit summary pending.'}</p>
        </div>
        <div class="score-badge-row">
          <span class="fit-badge match">Vector Fit: ${simPercent}%</span>
          ${hasScore ? `<span class="fit-badge eval">Interview Score: ${cand.score.toFixed(1)}/10</span>` : '<span class="fit-badge" style="background: rgba(255,255,255,0.05); color: var(--text-muted);">Not Interviewed</span>'}
        </div>
      </div>
      
      <div class="skills-diff-block">
        ${cand.matched_skills && cand.matched_skills.length > 0 ? `
          <div class="skills-group">
            <span class="lbl">Matched Skills:</span>
            <div class="tag-container">
              ${cand.matched_skills.slice(0, 8).map(sk => `<span class="ranked-pill matched">${sk}</span>`).join('')}
            </div>
          </div>
        ` : ''}

        ${cand.missing_skills && cand.missing_skills.length > 0 ? `
          <div class="skills-group">
            <span class="lbl">Missing Skills:</span>
            <div class="tag-container">
              ${cand.missing_skills.slice(0, 8).map(sk => `<span class="ranked-pill missing">${sk}</span>`).join('')}
            </div>
          </div>
        ` : ''}
      </div>
    `;
    elements.rankingResultsList.appendChild(card);
  });
}
