from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Sum
from .models import Transaction
from .forms import TransactionForm, UserUpdateForm, ProfileUpdateForm, UserRegisterForm
from groq import Groq
from django.conf import settings

# --- Authentication Views ---

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST) # Yahan naya form lagaya
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserRegisterForm() # Yahan bhi naya form
    return render(request, 'expenses/register.html', {'form': form})

# --- Main App Views ---

@login_required
def dashboard(request):
    # 1. Sirf logged-in user ka data
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    
    # 2. Totals calculate karna
    total_income = transactions.filter(transaction_type='INCOME').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expenses = transactions.filter(transaction_type='EXPENSE').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expenses

    # 3. AI Logic: Session se advice nikalo (Agar hai toh)
    ai_msg = request.session.get('ai_advice')
    
    # Message nikaalne ke baad session se delete kar do (Taaki page refresh pe gayab ho jaye)
    if ai_msg:
        del request.session['ai_advice']

    # 4. Context mein data pack karo
    context = {
        'transactions': transactions,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'ai_advice': ai_msg,  # <--- Ye naya data hai jo template mein jayega
    }
    
    return render(request, 'expenses/dashboard.html', context)
@login_required
def add_transaction(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            return redirect('dashboard')
    else:
        form = TransactionForm()
    return render(request, 'expenses/form.html', {'form': form, 'title': 'Add Transaction'})

@login_required
def update_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = TransactionForm(request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = TransactionForm(instance=transaction)
    return render(request, 'expenses/form.html', {'form': form, 'title': 'Edit Transaction'})

@login_required
def delete_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        transaction.delete()
        return redirect('dashboard')
    return render(request, 'expenses/delete.html', {'transaction': transaction})

# --- Settings View (Updated) ---
@login_required
def settings_page(request):
    if request.method == 'POST':
        # User form (Name/Email)
        u_form = UserUpdateForm(request.POST, instance=request.user)
        # Profile form (Image) - request.FILES zaroori hai
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            return redirect('settings') # Refresh page to show new image
            
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'expenses/settings.html', context)


@login_required
def get_ai_advice(request):
    # User Data Calculation
    transactions = Transaction.objects.filter(user=request.user)
    income = transactions.filter(transaction_type='INCOME').aggregate(Sum('amount'))['amount__sum'] or 0
    expense = transactions.filter(transaction_type='EXPENSE').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = income - expense

    # AI Prompt
    prompt = f"""
    I am a user with Income: {income}, Expenses: {expense}, Balance: {balance}.
    
    Act as a financial mentor.
    1. First line: Give a short analysis of my situation.
    2. Then, give 3 bullet points on how to save money.
    
    Start each bullet point with a "👉" emoji.
    Keep it clean and short. No bold, no markdown, just plain text.
    """

    try:
        # Check kar rahe hain ki Key load hui ya nahi
        if not settings.GROQ_API_KEY:
            raise ValueError("API Key missing! .env file check karo.")

        client = Groq(api_key=settings.GROQ_API_KEY)
        
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
        )
        advice = chat_completion.choices[0].message.content
        
    except Exception as e:
        # ---> YE LINE ADD KAR: Error ko Terminal mein print karo
        print("--------------------------------------------------")
        print(f"❌ GROQ ERROR: {e}")
        print("--------------------------------------------------")
        advice = f"Error: {e}" # Screen par bhi asli error dikhao

    request.session['ai_advice'] = advice
    return redirect('dashboard')