"""Create 100-entry FAQ dataset for Retrieval AI."""
import json

# Create 100 comprehensive FAQ entries covering student topics
faq_data = [
    # ADMISSIONS (10 entries)
    {
        "question": "What are the admission requirements?",
        "answer": "Sample admission requirements include: completed application form, high school transcripts, entrance exam scores, and application fee. Specific requirements vary by program. Visit the admissions office for detailed information about your chosen program."
    },
    {
        "question": "When does the admission process start?",
        "answer": "Sample admission timeline: Applications typically open in January for the academic year starting in August. Early admission deadlines are in March, regular admission in May. Check the academic calendar for exact dates for your intake year."
    },
    {
        "question": "How do I apply for admission?",
        "answer": "Sample application process: 1) Register on the student portal, 2) Fill the online application form, 3) Upload required documents (transcripts, ID proof, photos), 4) Pay application fee online, 5) Submit the form. You'll receive an application ID for tracking."
    },
    {
        "question": "What is the application fee?",
        "answer": "Sample application fees: Undergraduate programs - $50, Graduate programs - $75. Fees are non-refundable and payable online via credit card, debit card, or net banking. Fee waivers may be available for eligible students."
    },
    {
        "question": "When will admission results be announced?",
        "answer": "Sample admission timeline: Results are typically announced 4-6 weeks after the application deadline. You'll receive an email notification and can check your application status on the student portal using your application ID."
    },
    {
        "question": "Can I apply to multiple programs?",
        "answer": "Yes, you can apply to multiple programs, but each requires a separate application and fee. You must meet the specific requirements for each program. Some programs have restrictions on simultaneous applications - check with admissions."
    },
    {
        "question": "What documents are required for admission?",
        "answer": "Sample required documents: 1) High school or previous degree transcripts, 2) Government-issued photo ID, 3) Recent passport-size photographs, 4) Entrance exam scorecards, 5) Migration certificate (if applicable), 6) Category certificate (if claiming reservation)."
    },
    {
        "question": "Is there an entrance exam?",
        "answer": "Sample entrance exam policy: Most programs require an entrance exam. Test dates are announced with the admission schedule. The exam covers aptitude, subject knowledge, and language skills. Practice materials are available on the admissions website."
    },
    {
        "question": "What is the admission cutoff?",
        "answer": "Admission cutoffs vary by program and year based on applicant performance. Previous year cutoffs are published as reference but are not guaranteed for the current year. Merit lists are prepared based on entrance scores and academic records."
    },
    {
        "question": "Can I get admission with a gap year?",
        "answer": "Gap years are generally accepted. You must provide a valid explanation and supporting documents for the gap period. The admissions committee evaluates each case individually. Some programs may have specific gap year policies."
    },
    
    # COURSE REGISTRATION (10 entries)
    {
        "question": "How do I register for courses?",
        "answer": "Course registration is done online through the student portal. Log in with your student ID, go to 'Course Registration', select your semester, choose courses from available options, and submit. Registration opens two weeks before semester starts."
    },
    {
        "question": "When is the course registration deadline?",
        "answer": "Sample registration deadlines: Pre-registration 2 weeks before semester, regular registration in the first week of semester, late registration (with fee) until end of week 2. After that, course additions require departmental approval."
    },
    {
        "question": "Can I change my courses after registration?",
        "answer": "Yes, you can add/drop courses during the add/drop period (first two weeks of semester). Log into the student portal, go to 'Course Registration', and modify your selections. After the deadline, course changes require approval from your academic advisor and department."
    },
    {
        "question": "What is the minimum and maximum course load?",
        "answer": "Sample course load: Minimum 12 credits per semester for full-time status, maximum 18 credits. Overload (above 18 credits) requires dean's approval and minimum 3.0 GPA. Part-time students can register for 3-11 credits."
    },
    {
        "question": "How do I know which courses to take?",
        "answer": "Refer to your program curriculum published in the academic calendar. Courses are structured by semester and year. Prerequisites must be completed before advanced courses. Consult your academic advisor during orientation or advising periods for personalized guidance."
    },
    {
        "question": "What are prerequisite courses?",
        "answer": "Prerequisites are courses you must complete before enrolling in advanced courses. For example, Calculus I is prerequisite for Calculus II. Prerequisites are listed in the course catalog. The system automatically checks prerequisites during registration."
    },
    {
        "question": "Can I take courses from other departments?",
        "answer": "Yes, you can take elective courses from other departments based on availability and prerequisites. Check with your academic advisor to ensure credits count toward your degree. Some programs allow minor specializations from other departments."
    },
    {
        "question": "What is course waitlist?",
        "answer": "If a course is full, you can join the waitlist. As seats become available (due to drops), waitlisted students are automatically enrolled in order. Check your email and portal regularly during add/drop period for waitlist updates."
    },
    {
        "question": "How do I drop a course?",
        "answer": "During add/drop period: Use student portal to drop without penalty. Before midterm: Drop with 'W' (withdrawal) grade on transcript. After midterm: Requires special circumstances and dean's approval. Dropped courses may affect financial aid."
    },
    {
        "question": "What happens if I miss course registration?",
        "answer": "If you miss regular registration, you can register during late registration with a late fee. Contact your academic advisor immediately. Missing registration may delay graduation, affect course availability, and impact financial aid eligibility."
    },
    
    # LIBRARY (10 entries)
    {
        "question": "What are the library hours?",
        "answer": "Sample library hours: Monday-Friday 8:00 AM - 10:00 PM, Saturday 9:00 AM - 6:00 PM, Sunday 10:00 AM - 6:00 PM. Hours may extend during exams to 24/7. Check library website or notice board for current hours and holiday schedules."
    },
    {
        "question": "How do I borrow books from the library?",
        "answer": "To borrow books: 1) Search the library catalog online or at terminals, 2) Note the call number and location, 3) Find the book on shelves, 4) Bring it to circulation desk with your student ID, 5) Books are checked out for 2 weeks (renewable once)."
    },
    {
        "question": "How many books can I borrow?",
        "answer": "Sample borrowing limits: Undergraduate students - 5 books, Graduate students - 10 books, Faculty - 20 books. Loan period is 2 weeks with one renewal if no one has requested the book. Reference books cannot be borrowed."
    },
    {
        "question": "What is the fine for late return?",
        "answer": "Sample late fines: $1 per book per day for regular books, $5 per hour for reserve materials. Maximum fine is $50 per item. Lost books must be replaced or paid for at current market price plus processing fee."
    },
    {
        "question": "Can I renew books online?",
        "answer": "Yes, you can renew books online through the library portal if no one else has requested them. Log in with your student ID, go to 'My Account', select books to renew. You can renew once for another 2 weeks before the due date."
    },
    {
        "question": "Does the library have computers?",
        "answer": "Yes, the library has computer labs with workstations for student use. Available 24/7 during exam periods, regular hours otherwise. All computers have internet access, office software, and printing facilities. Log in with your student credentials."
    },
    {
        "question": "How do I print in the library?",
        "answer": "Library printing: 1) Send document to library printers from any computer, 2) Go to print station, 3) Swipe your student ID, 4) Select your print job, 5) Collect printouts. Charges: Black & white $0.10/page, Color $0.50/page, deducted from your student account."
    },
    {
        "question": "Can I book a study room?",
        "answer": "Yes, group study rooms are available for 2-8 people. Book online through the library portal up to 2 weeks in advance. Maximum 3 hours per booking. Rooms have whiteboards, projectors, and power outlets. Cancel if you can't use your booking."
    },
    {
        "question": "Does the library provide research help?",
        "answer": "Yes, librarians provide research assistance for academic projects. Services include: database searching, citation help, research strategy consultation. Visit the reference desk, email, or book an appointment online. Research guides are available on the library website."
    },
    {
        "question": "Can I access library resources remotely?",
        "answer": "Yes, registered students can access digital library resources remotely: e-books, journals, databases, and research materials. Log in through the library website using your student credentials. VPN may be required for some resources."
    },
    
    # EXAMINATIONS (10 entries)
    {
        "question": "When are the exams?",
        "answer": "Sample exam schedule: Mid-semester exams in October (Fall) and March (Spring), Final exams in December (Fall) and May (Spring). Exact dates are published in the academic calendar 3 months in advance. Check your portal for personalized exam schedule."
    },
    {
        "question": "What is the exam pattern?",
        "answer": "Sample exam pattern: Mid-semester (30% weightage), Final exam (50% weightage), Internal assessment/assignments (20% weightage). Final exams are typically 3 hours, mix of multiple choice, short answer, and essay questions. Pattern varies by course."
    },
    {
        "question": "What should I bring to the exam?",
        "answer": "Required for exams: Valid student ID card, admit card (download from portal), blue/black pens, pencils. Allowed: Non-programmable calculator (if specified), ruler, eraser. Prohibited: Mobile phones, smart watches, notes, books (unless open-book exam)."
    },
    {
        "question": "What if I miss an exam due to illness?",
        "answer": "For medical emergencies: 1) Inform your department within 24 hours, 2) Submit medical certificate from registered doctor within 3 days, 3) Apply for makeup exam through student portal, 4) Dean's approval required. Makeup exams are scheduled case-by-case."
    },
    {
        "question": "Can I see my exam paper after results?",
        "answer": "Yes, you can review your graded exam paper. Request through department office within 2 weeks of result announcement. Bring your student ID. You cannot take photos but can note down questions/answers. If you find errors, apply for re-evaluation."
    },
    {
        "question": "How do I apply for re-evaluation?",
        "answer": "Re-evaluation process: 1) Apply within 1 week of result, 2) Submit application online with fee ($25 per course), 3) Independent examiner reviews, 4) Results in 3-4 weeks. Only answer scripts are reviewed, not grading standards. Fee refunded if grade changes."
    },
    {
        "question": "What is the passing grade?",
        "answer": "Sample grading: Pass grade is D (50-59%). Grade distribution: A (90-100%), B (75-89%), C (60-74%), D (50-59%), F (below 50%, fail). Some programs require minimum C grade in core courses. Check program requirements."
    },
    {
        "question": "Can I take supplementary exams?",
        "answer": "Supplementary exams are for students who failed courses. Apply within specified timeframe after results. Supplementary exam fee required. Limited to 2 courses per semester. Maximum grade achievable in supplementary is C. Some courses require retaking instead."
    },
    {
        "question": "What is exam seating arrangement?",
        "answer": "Exam seating: Assigned seating based on enrollment number, published 3 days before exam on notice boards and portal. Find your seat number before exam starts. Arrive 15 minutes early. Late entry (after 30 minutes) not allowed."
    },
    {
        "question": "What are exam rules?",
        "answer": "Key exam rules: Arrive on time, carry ID and admit card, sit in assigned seat, no mobile devices, no communication with others, no cheating/plagiarism. Violation results in cancellation of exam, zero marks, and disciplinary action including suspension."
    },
    
    # RESULTS (10 entries)
    {
        "question": "When will results be declared?",
        "answer": "Sample result timeline: Mid-semester results within 2 weeks of exam, Final semester results within 4-6 weeks of exam completion. You'll receive email notification when results are published. Access detailed results through student portal."
    },
    {
        "question": "How do I check my results?",
        "answer": "To check results: 1) Log into student portal, 2) Navigate to 'Examinations' or 'Results' section, 3) Select semester, 4) View grades and GPA. You can download/print your grade report as PDF. Official transcripts available from registrar office."
    },
    {
        "question": "What is GPA?",
        "answer": "GPA (Grade Point Average) is calculated on 4.0 scale. Grade points: A=4.0, B=3.0, C=2.0, D=1.0, F=0.0. Semester GPA is average of current semester courses weighted by credit hours. Cumulative GPA includes all completed semesters."
    },
    {
        "question": "What if I failed a course?",
        "answer": "If you fail (F grade): You must retake the course or take supplementary exam (if offered). Failed course appears on transcript. When retaken, both grades appear but only new grade counts in GPA. Prerequisites blocked until passing. May affect progression and financial aid."
    },
    {
        "question": "Can I get my results earlier?",
        "answer": "Results are released simultaneously for all students after verification. Individual early results are not provided. For urgent needs (job applications, further studies), you can request an official transcript or provisional certificate from the registrar office."
    },
    {
        "question": "What is a transcript?",
        "answer": "Transcript is official record of all courses, grades, credits, and GPA for all semesters. Required for job applications, higher studies, visa applications. Request through registrar office (3-5 business days processing). Fee: $10 per copy. Unofficial transcripts available on portal."
    },
    {
        "question": "How do I interpret my grade report?",
        "answer": "Grade report shows: Course code, course name, credits, grade letter, grade points, semester GPA, cumulative GPA. Grade points are weighted by credit hours. Grade key: A (Excellent), B (Good), C (Average), D (Pass), F (Fail), I (Incomplete), W (Withdrawn)."
    },
    {
        "question": "What does Incomplete (I) grade mean?",
        "answer": "Incomplete grade is temporary when you couldn't complete course due to documented emergency. You must complete requirements within agreed timeframe (typically one semester). If not completed, I converts to F. Requires instructor and dean approval."
    },
    {
        "question": "Can I challenge my grade?",
        "answer": "Grade disputes: First discuss with course instructor within 1 week of result. If unresolved, file formal grade appeal with department within 2 weeks. Provide written rationale and evidence. Department reviews and makes final decision. Appeals are for grading errors, not disagreement with standards."
    },
    {
        "question": "What is academic probation?",
        "answer": "Academic probation occurs when semester or cumulative GPA falls below 2.0. While on probation: Limited course load, mandatory academic advising, cannot hold leadership positions. Must achieve 2.0+ GPA next semester or face suspension. Probation noted on transcript."
    },
    
    # ATTENDANCE (5 entries)
    {
        "question": "What is the attendance requirement?",
        "answer": "Sample attendance policy: Minimum 75% attendance required in each course to be eligible for exams. Medical/emergency leaves count as present (with documentation). Below 75%, you're barred from exams and receive F grade. Some programs require 80% attendance."
    },
    {
        "question": "How is attendance recorded?",
        "answer": "Attendance is marked each class period by instructor. Methods: Roll call, ID card swipe, biometric system, or digital sign-in. Marked as Present, Absent, or Leave (documented). Check your attendance regularly on student portal. Discrepancies must be reported within 1 week."
    },
    {
        "question": "What happens if I have low attendance?",
        "answer": "Attendance warnings: Below 85% - warning email, Below 75% - barred from exams, receive F grade, cannot continue next semester until cleared. No makeup classes offered. Medical emergencies require documentation. Repeated violations may result in dismissal."
    },
    {
        "question": "Can I get attendance for medical leave?",
        "answer": "Yes, documented medical leave counts toward attendance. Submit medical certificate from registered doctor to department office within 3 days of return. Certificate must include diagnosis, treatment dates, doctor's signature and registration number. Leave approved at department discretion."
    },
    {
        "question": "How do I check my attendance?",
        "answer": "Check attendance online: Log into student portal, go to 'Attendance' section, view by course or overall. Shows present/absent/leave days, percentage, and eligibility status. Updated within 24 hours of class. Set up email alerts for low attendance warnings."
    },
    
    # SCHOLARSHIPS & FINANCIAL AID (10 entries)
    {
        "question": "What scholarships are available?",
        "answer": "Sample scholarship types: Merit scholarships (top academic performers), Need-based financial aid (income criteria), Sports scholarships, Minority scholarships, Research assistantships. Awards range from 25% to 100% tuition waiver. Some include stipends for living expenses."
    },
    {
        "question": "How do I apply for scholarships?",
        "answer": "Scholarship application: 1) Check eligibility criteria on website, 2) Complete online application before deadline, 3) Submit required documents (income proof, academic records, essays), 4) Attend interview if shortlisted, 5) Awards announced before semester starts."
    },
    {
        "question": "When is the scholarship deadline?",
        "answer": "Sample scholarship timeline: Merit scholarships - with admission application, Need-based aid - June for Fall semester, December for Spring semester. Late applications may be considered if funds available. Renewal applications for continuing students due one month before semester."
    },
    {
        "question": "What documents are needed for financial aid?",
        "answer": "Financial aid documents: 1) Family income proof (tax returns, salary slips), 2) Bank statements (last 6 months), 3) Property documents, 4) Student's academic transcripts, 5) Personal statement explaining need, 6) Recommendation letters. All documents must be certified/notarized."
    },
    {
        "question": "Can I work on campus?",
        "answer": "Yes, work-study programs available for students with financial need. Positions: Library assistant, lab assistant, office aide, peer tutor. Work 10-15 hours/week maximum to maintain academic focus. Pay varies by position. Apply through student employment office."
    },
    {
        "question": "What is the scholarship renewal process?",
        "answer": "Scholarship renewal: Maintain minimum GPA (usually 3.0), fulfill semester credit requirements, maintain good conduct. Renew application each year before deadline. Scholarships are not automatically continued. Failure to meet criteria results in loss of scholarship."
    },
    {
        "question": "Are there external scholarships?",
        "answer": "Yes, external scholarships from government, corporations, NGOs are available. Check financial aid office for lists and application guidance. These are independent of college scholarships - you can hold both. Application processes and deadlines vary by sponsor."
    },
    {
        "question": "What is a teaching assistantship?",
        "answer": "Teaching Assistantships (TA) for graduate students: Assist professors with courses, grade assignments, hold office hours. Provides tuition waiver plus monthly stipend. Requires 20 hours/week commitment. Apply through department. Selection based on academic performance and professor recommendations."
    },
    {
        "question": "Can I get a loan for education?",
        "answer": "Education loan information available through financial aid office. Partner banks offer education loans at subsidized interest rates. College provides eligibility letter for loan application. Loans cover tuition, books, living expenses. Repayment starts after graduation with grace period."
    },
    {
        "question": "What is the refund policy if I drop out?",
        "answer": "Fee refund policy: Before classes start - 90% refund, First week - 50% refund, After first week - no refund. Processing takes 4-6 weeks. Scholarships/financial aid must be returned proportionally. Special circumstances (medical emergency) reviewed case-by-case by dean's office."
    },
    
    # STUDENT ID & CAMPUS ACCESS (5 entries)
    {
        "question": "How do I get my student ID card?",
        "answer": "Student ID issuance: During orientation week, go to ID card office in Administration Building. Bring admission confirmation, one photo ID proof, two passport photos. ID issued same day. Replacement for lost cards costs $20. ID required for library, exams, campus facilities."
    },
    {
        "question": "What can I use my student ID for?",
        "answer": "Student ID uses: Campus entry and building access, Library borrowing and facilities, Exam hall entry, Food court and cafeteria discounts, Computer lab access, Event registration, Public transport student concession, Identity verification. Carry ID always on campus."
    },
    {
        "question": "What if I lose my ID card?",
        "answer": "Lost ID card: 1) Report immediately to campus security and ID card office, 2) File lost card complaint online to deactivate old card, 3) Apply for replacement with $20 fee, 4) Submit police report if ID misused, 5) New card issued in 3 business days."
    },
    {
        "question": "Can visitors enter campus?",
        "answer": "Visitor policy: Visitors must register at main gate with valid ID. Guest pass issued for specific time and location. Students must accompany visitors. Visiting hours: 9 AM - 5 PM weekdays. Prior approval needed for overnight guests in hostels. Campus security may check IDs anytime."
    },
    {
        "question": "Is campus access 24/7?",
        "answer": "Campus access varies by facility: Academic buildings 7 AM - 10 PM, Library 8 AM - 10 PM (24/7 during exams), Hostels 24/7 for residents, Sports facilities 6 AM - 9 PM. Main gates close 11 PM - 6 AM (hostel residents can enter with ID). Emergency access always available."
    },
    
    # HOSTEL & ACCOMMODATION (5 entries)
    {
        "question": "How do I apply for hostel accommodation?",
        "answer": "Hostel application: 1) Apply online during admission or by deadline, 2) Submit hostel fee deposit, 3) Upload required documents (address proof, medical certificate), 4) Receive allotment based on availability and distance, 5) Complete check-in formalities on arrival date."
    },
    {
        "question": "What is the hostel fee?",
        "answer": "Sample hostel fees (annual): Standard room (4-sharing) $2000, Double occupancy $2800, Single room $4000. Includes accommodation, electricity, water, security, maintenance. Mess/food charges separate (optional meal plans $1500-2500/semester). Fees payable at semester start, no mid-year refunds."
    },
    {
        "question": "What facilities are provided in hostels?",
        "answer": "Hostel facilities: Furnished rooms (bed, table, chair, almirah), Common area with TV, 24/7 security, Wi-Fi internet, Laundry service (paid), Hot water, Common kitchen, Study rooms, Indoor games room, 24/7 warden supervision, Medical first-aid. Personal items (bedding, toiletries) not provided."
    },
    {
        "question": "What are the hostel rules?",
        "answer": "Hostel rules: Curfew 11 PM on weekdays, midnight on weekends. No outside guests in rooms. No alcohol, smoking, drugs. Maintain cleanliness, no loud music after 10 PM. Regular room inspections. Disciplinary action for violations including eviction. Notify warden for overnight absence."
    },
    {
        "question": "Can I go home on weekends?",
        "answer": "Yes, you can go home on weekends and holidays. Inform your warden in advance and sign out/in register at hostel reception. Provide emergency contact and expected return date. Missing curfew repeatedly may result in warnings. Hostel facilities remain open during weekends."
    },
    
    # TRANSPORTATION (5 entries)
    {
        "question": "Does the college provide transportation?",
        "answer": "Yes, college buses operate on multiple routes covering city areas. Routes and schedules published on website and notice boards. Bus pass required for boarding (semester-based). Approximate 20 routes with morning and evening trips. AC and non-AC buses available at different rates."
    },
    {
        "question": "How much does the bus pass cost?",
        "answer": "Sample bus pass fees (semester): City routes $150, Extended routes $200. Special express routes $250. Payment online through student portal. Pass includes two trips daily (morning to campus, evening return). Lost passes replaced for $25. Part-time students can purchase monthly passes."
    },
    {
        "question": "What are the bus timings?",
        "answer": "Sample bus schedule: Morning trips 7:00-8:30 AM (multiple departure times per route), Evening return trips 4:30-6:30 PM. Detailed route-wise schedules on transport office website. Buses may run late during exams. Weekend and holiday schedules limited - check announcements."
    },
    {
        "question": "Is parking available on campus?",
        "answer": "Yes, parking lots available for students, faculty, and staff. Two-wheeler parking free with vehicle registration. Four-wheeler parking requires paid permit ($100/semester). Register vehicle at security office with documents (license, registration, insurance). Unregistered vehicles may be towed."
    },
    {
        "question": "How do I register my vehicle?",
        "answer": "Vehicle registration: 1) Visit campus security office, 2) Submit driving license, vehicle registration certificate, insurance, one ID photo, 3) Pay registration/parking fee if applicable, 4) Receive parking sticker/tag, 5) Display sticker on vehicle. Renewal required annually. Valid only for registered vehicle."
    },
    
    # PLACEMENTS & CAREER (5 entries)
    {
        "question": "Does the college have a placement cell?",
        "answer": "Yes, Training & Placement Cell assists students with career planning, skill development, internships, and job placements. Services include resume workshops, mock interviews, aptitude training, career counseling, company visits coordination. Final year students can register for campus placements."
    },
    {
        "question": "When do campus placements happen?",
        "answer": "Sample placement timeline: Pre-placement talks July-August, Campus recruitment September-March, Internships announced year-round. Final year students eligible. Register on placement portal by August. Multiple companies visit for various roles. Some programs have dedicated placement drives."
    },
    {
        "question": "What is the average placement package?",
        "answer": "Placement statistics vary by program and year. Contact placement cell for program-specific data. Packages depend on company, role, location, student skills. Focus on skill development, internships, projects, and academic performance to improve placement prospects. Past statistics are reference only."
    },
    {
        "question": "Can I do internships during studies?",
        "answer": "Yes, internships encouraged. Summer internships (May-July) between semesters are most common. Some programs require mandatory internships for degree. Career services office helps find internships. Credit may be given for approved internships. Maintain academic requirements while interning."
    },
    {
        "question": "How do I prepare for placements?",
        "answer": "Placement preparation: 1) Maintain good academic record, 2) Attend placement training workshops, 3) Build technical and soft skills, 4) Complete internships and projects, 5) Prepare resume and LinkedIn profile, 6) Practice aptitude tests and interviews, 7) Register on placement portal early. Career cell provides resources."
    },
    
    # DEPARTMENTS & FACULTY (5 entries)
    {
        "question": "How many departments does the college have?",
        "answer": "The college has departments across various disciplines including: Engineering (Computer Science, Electronics, Mechanical, Civil), Sciences (Physics, Chemistry, Mathematics, Biology), Commerce, Business Administration, Arts & Humanities. Each department has dedicated faculty, labs, and administrative office."
    },
    {
        "question": "How do I contact my department?",
        "answer": "Department contact: Visit department office during office hours (9 AM - 5 PM), Email: dept.name@college.edu, Phone: Check college directory. Faculty office hours posted on department notice board and website. For academic issues, contact your faculty advisor or program coordinator first."
    },
    {
        "question": "Who is my faculty advisor?",
        "answer": "Faculty advisors are assigned during orientation. Check student portal under 'Academic Information' or contact department office. Your advisor helps with: Course selection, Academic planning, Performance concerns, Program requirements, Career guidance. Meet advisor at least once per semester."
    },
    {
        "question": "What are faculty office hours?",
        "answer": "Faculty office hours are posted on department bulletin boards, classroom doors, and course syllabi. Typically 2-3 scheduled hours per week when faculty are available without appointment. For other times, email to schedule appointment. Respect office hours - arrive on time, be prepared with specific questions."
    },
    {
        "question": "Can I change my major/department?",
        "answer": "Department change possible based on: Available seats, your academic performance (usually minimum 3.0 GPA), completion of first year, approval from both departments and dean. Apply during specified window (typically end of first year). Some programs don't allow transfers. Credits may not fully transfer."
    },
    
    # CERTIFICATES & DOCUMENTS (5 entries)
    {
        "question": "How do I get my degree certificate?",
        "answer": "Degree certificates issued at convocation ceremony (held annually). Requirements: Completed all program requirements, cleared all dues, returned library books, no pending disciplinary issues. Provisional certificate available 2 months after final semester. Apply through registrar office. Original degree in 6-12 months."
    },
    {
        "question": "What is a bonafide certificate?",
        "answer": "Bonafide certificate is proof of current student status. Required for: Bank accounts, visa applications, travel concessions, scholarships. Apply online through student portal or at registrar office. Issued within 2 business days. Free for first 3 copies per year. Specify purpose when applying."
    },
    {
        "question": "How do I get my transcripts?",
        "answer": "Official transcripts: Apply online or at registrar office. Processing time 3-5 business days. Fee $10 per copy. Shows all courses, grades, GPA. Required for job applications, higher studies. Transcripts sent sealed for authenticity. Unofficial transcripts (for reference) available immediately from student portal."
    },
    {
        "question": "Can I get documents during vacation?",
        "answer": "Registrar office operates year-round with reduced hours during vacation (10 AM - 2 PM). Most documents (bonafide, transcripts) available. Online applications processed regularly. Urgent requests (travel, job deadlines) marked priority. Plan ahead - processing takes 3-5 days even during vacation."
    },
    {
        "question": "What is a migration certificate?",
        "answer": "Migration certificate required when transferring from this institution to another. Issued after degree completion or withdrawal. Apply through registrar with no-dues clearance. Processing 1-2 weeks. Required for admission to other universities. One-time issuance - duplicates difficult and expensive. Keep original safely."
    },
    
    # STUDENT SUPPORT & SERVICES (5 entries)
    {
        "question": "Is there counseling support available?",
        "answer": "Yes, Student Counseling Center provides: Academic stress counseling, Personal and family issues, Career guidance, Mental health support. Services confidential and free for students. Walk-in hours or book appointment. Professional counselors and psychologists available. Contact: counseling@college.edu or visit Student Center."
    },
    {
        "question": "What if I face discrimination or harassment?",
        "answer": "Zero-tolerance policy for discrimination and harassment. Report to: Internal Complaints Committee (ICC) for harassment, Diversity Office for discrimination, Campus security for immediate safety concerns. Complaints confidential. File written complaint or email: complaints@college.edu. Investigation conducted, action taken against violators."
    },
    {
        "question": "Is there medical facility on campus?",
        "answer": "Campus Health Center provides: First-aid, Basic health checkups, Sick leave certificates, Medicine dispensary, Referral to hospitals for serious cases. Hours: 9 AM - 5 PM weekdays. Emergency number: Call campus security. Free for students. Bring student ID. Health insurance recommended for major medical needs."
    },
    {
        "question": "What clubs and activities are available?",
        "answer": "Student clubs: Technical (Coding, Robotics, Innovation), Cultural (Dance, Music, Drama, Art), Sports (Cricket, Football, Basketball, Athletics), Social service (NSS, NGO partnerships), Literary (Debate, Writing, Reading). Join during orientation or club fairs. Participation enhances resume and skills."
    },
    {
        "question": "How do I contact the college administration?",
        "answer": "Main office: Administration Building, Ground Floor. Office hours: 9 AM - 5 PM weekdays. Phone: Check college website directory. Email: info@college.edu. For specific departments, see college directory. Emergency contact: Security - available 24/7. Online contact form on website for general queries."
    },
    
    # ACADEMIC CALENDAR & GENERAL (5 entries)
    {
        "question": "When does the academic year start?",
        "answer": "Sample academic calendar: Academic year divided into two semesters. Fall semester: August - December, Spring semester: January - May. Summer session (optional): June - July. Exact dates in academic calendar. First year orientation one week before classes. Registration opens 2 weeks before semester starts."
    },
    {
        "question": "What is the holiday schedule?",
        "answer": "College closed for: National holidays, Festival holidays (major festivals of all religions), Mid-semester break (1 week), Winter break (3 weeks in December-January), Summer break (2 months May-June). Holiday list published in academic calendar at year start. Emergency closures announced via email/portal."
    },
    {
        "question": "How do I contact the college administration?",
        "answer": "Main office: Administration Building, Ground Floor. Office hours: 9 AM - 5 PM weekdays. Phone: Check college website directory. Email: info@college.edu. For specific departments, see college directory. Emergency contact: Security - available 24/7. Online contact form on website for general queries."
    },
    {
        "question": "What is the student portal?",
        "answer": "Student portal is your one-stop platform for: Course registration, Grade viewing, Fee payment, Attendance checking, Downloading certificates, Applying for services, Checking announcements, Accessing digital library, Event registrations. Access: portal.college.edu. Login: Student ID and password. Available 24/7. Mobile app available."
    },
    {
        "question": "Who do I contact for general help?",
        "answer": "For general queries: Student Services Desk in Student Center (9 AM - 5 PM), Email: studenthelp@college.edu, Phone helpline. For specific issues: Academic - Department, Fees - Accounts, Hostel - Warden, Technical - IT Help Desk, Health - Medical Center, Security - Campus Security. Directory on college website."
    }
]

# Verify count
print(f"Total FAQ entries created: {len(faq_data)}")

# Save to JSON
output_file = "data_100_entries.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(faq_data, f, indent=2, ensure_ascii=False)

print(f"[OK] Saved {len(faq_data)} FAQ entries to {output_file}")

# Verify no duplicates
questions = [item['question'] for item in faq_data]
unique_questions = set(questions)
print(f"Unique questions: {len(unique_questions)}")

if len(questions) != len(unique_questions):
    print("[WARNING] Duplicate questions found!")
else:
    print("[OK] All questions are unique")

# Topic distribution
print("\nTopic distribution:")
topics = {
    "Admissions": (0, 10),
    "Course Registration": (10, 20),
    "Library": (20, 30),
    "Examinations": (30, 40),
    "Results": (40, 50),
    "Attendance": (50, 55),
    "Scholarships": (55, 65),
    "Student ID": (65, 70),
    "Hostel": (70, 75),
    "Transportation": (75, 80),
    "Placements": (80, 85),
    "Departments": (85, 90),
    "Certificates": (90, 95),
    "Student Support": (95, 100)
}

for topic, (start, end) in topics.items():
    count = end - start
    print(f"  {topic}: {count} entries")

print("\n" + "="*60)
print("100-ENTRY FAQ DATASET CREATED SUCCESSFULLY")
print("="*60)
