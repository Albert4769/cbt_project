from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator, EmptyPage
from django.http import HttpResponseRedirect
from .models import Subject, Question, Result
import random

# =======================
# STUDENT VIEWS
# =======================

@login_required
def subject_list(request):
    """Display all subjects available for students to take exams."""
    subjects = Subject.objects.all()
    return render(request, 'exam/subjects.html', {'subjects': subjects})


@login_required
def start_exam(request, subject_id):
    """
    Start or continue an exam for a given subject.
    Handles:
      - Pagination (1 question per page)
      - Saving user answers in session
      - Navigating next/previous
      - Submitting the exam
    """
    subject = get_object_or_404(Subject, id=subject_id)
    session_key = f'exam_{subject.id}'

    # Initialize exam session if not present
    if session_key not in request.session:
        questions = list(Question.objects.filter(subject=subject))
        random.shuffle(questions)
        selected_questions = questions[:30]  # pick 30 questions randomly
        request.session[session_key] = {
            'questions': [q.id for q in selected_questions],
            'answers': {}  # stores {question_id: selected_option}
        }

    exam_data = request.session[session_key]
    question_ids = exam_data['questions']

    # Fetch questions in the original order
    question_map = {q.id: q for q in Question.objects.filter(id__in=question_ids)}
    questions = [question_map[qid] for qid in question_ids if qid in question_map]

    if not questions:
        # No questions available
        return render(request, 'exam/exam.html', {
            'subject': subject,
            'page_obj': None,
            'total_questions': 0,
            'current_page': 0,
            'answers': {},
            'time_limit': 0,
        })

    # Pagination: 1 question per page
    paginator = Paginator(questions, 1)
    page_number = request.GET.get('page', 1)
    try:
        page_number = int(page_number)
        page_obj = paginator.page(page_number)
    except (ValueError, EmptyPage):
        page_number = 1
        page_obj = paginator.page(page_number)

    if request.method == 'POST':
        q_id = request.POST.get('question_id')
        selected = request.POST.get('answer')

        if q_id and selected:
            exam_data['answers'][str(q_id)] = selected
            request.session.modified = True  # mark session as modified

        # Submit exam either manually or automatically on last page
        if 'submit_exam' in request.POST or page_number == paginator.num_pages:
            score = sum(
                1 for q in questions
                if exam_data['answers'].get(str(q.id)) == q.correct_option
            )
            result = Result.objects.create(
                student=request.user,
                subject=subject,
                score=score,
                total=len(questions),
                answers=exam_data['answers']
            )
            # Clear session
            if session_key in request.session:
                del request.session[session_key]
            request.session['result_id'] = result.id
            return redirect('exam:review_exam', result_id=result.id)

        # Navigate Next / Previous
        if 'next' in request.POST:
            next_page = min(page_number + 1, paginator.num_pages)
            return HttpResponseRedirect(f'{request.path}?page={next_page}')
        elif 'previous' in request.POST:
            prev_page = max(page_number - 1, 1)
            return HttpResponseRedirect(f'{request.path}?page={prev_page}')

    # Navigation buttons
    prev_page = page_number - 1 if page_number > 1 else None
    next_page = page_number + 1 if page_number < paginator.num_pages else None

    return render(request, 'exam/exam.html', {
        'subject': subject,
        'page_obj': page_obj,
        'total_questions': paginator.num_pages,
        'current_page': page_number,
        'answers': exam_data['answers'],
        'time_limit': 15 * 60,  # 15 minutes
        'prev_page': prev_page,
        'next_page': next_page,
    })


@login_required
def review_exam(request, result_id):
    """
    Review submitted exam:
      - Show all questions
      - Indicate user's answer and correct answer
      - Highlight correct/incorrect
    """
    result = get_object_or_404(Result, id=result_id, student=request.user)
    question_ids = result.answers.keys()
    questions = Question.objects.filter(id__in=question_ids)
    question_map = {q.id: q for q in questions}

    review_list = []
    for qid_str, user_answer in result.answers.items():
        qid = int(qid_str)
        question = question_map.get(qid)
        if not question:
            continue
        review_list.append({
            'question': question,
            'user_answer': user_answer,
            'correct_answer': question.correct_option,
            'is_correct': user_answer == question.correct_option
        })

    return render(request, 'exam/review.html', {
        'subject': result.subject,
        'review_list': review_list,
        'score': result.score,
        'total': result.total
    })


@login_required
def result_view(request):
    """Redirect to review page for the most recently submitted exam."""
    result_id = request.session.get('result_id')
    if not result_id:
        return redirect('exam:subject_list')
    return redirect('exam:review_exam', result_id=result_id)


# =======================
# TEACHER / STAFF VIEWS
# =======================

@staff_member_required
def teacher_dashboard(request):
    """Staff dashboard: list subjects for management."""
    subjects = Subject.objects.all()
    return render(request, 'exam/teacher_dashboard.html', {'subjects': subjects})
