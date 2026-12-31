import json
import hmac
import hashlib
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.http import Http404, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from .models import Donation
from .forms import DonationForm


def donate_view(request):
    if request.method == 'POST':
        form = DonationForm(request.POST)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.status = 'pending'
            donation.save()
            if settings.RAZORPAY_KEY_ID:
                try:
                    import razorpay
                    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
                    order_amount = int(donation.amount * 100)
                    rz_order = client.order.create({'amount': order_amount, 'currency': 'INR', 'payment_capture': 1})
                    donation.razorpay_order_id = rz_order['id']
                    donation.save()
                    context = {
                        'donation': donation,
                        'razorpay_key': settings.RAZORPAY_KEY_ID,
                        'razorpay_order_id': rz_order['id'],
                        'amount': order_amount,
                    }
                    return render(request, 'donations/payment.html', context)
                except Exception:
                    pass
            donation.status = 'completed'
            donation.save()
            return redirect('donation_success', pk=donation.pk)
    else:
        initial = {}
        project_id = request.GET.get('project')
        if project_id:
            try:
                from core.models import Project
                matched_pk = Project.objects.filter(pk=project_id).values_list('pk', flat=True).first()
                if matched_pk:
                    initial['project'] = matched_pk
            except Exception:
                pass
        form = DonationForm(initial=initial)
    return render(request, 'donations/donate.html', {'form': form, 'razorpay_key': settings.RAZORPAY_KEY_ID})


@csrf_exempt
def verify_payment(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except (ValueError, TypeError):
            return JsonResponse({'status': 'invalid'}, status=400)
        razorpay_order_id = data.get('razorpay_order_id', '')
        razorpay_payment_id = data.get('razorpay_payment_id', '')
        razorpay_signature = data.get('razorpay_signature', '')
        if not (razorpay_order_id and razorpay_payment_id and razorpay_signature and settings.RAZORPAY_KEY_SECRET):
            return JsonResponse({'status': 'failed'}, status=400)
        key_secret = settings.RAZORPAY_KEY_SECRET.encode()
        generated_signature = hmac.new(
            key_secret,
            f'{razorpay_order_id}|{razorpay_payment_id}'.encode(),
            hashlib.sha256
        ).hexdigest()
        if hmac.compare_digest(generated_signature, razorpay_signature):
            try:
                donation = Donation.objects.get(razorpay_order_id=razorpay_order_id)
            except Donation.DoesNotExist:
                return JsonResponse({'status': 'failed'}, status=404)
            donation.razorpay_payment_id = razorpay_payment_id
            donation.status = 'completed'
            donation.save()
            return JsonResponse({'status': 'success', 'pk': donation.pk})
        return JsonResponse({'status': 'failed'}, status=400)
    return JsonResponse({'status': 'invalid'}, status=400)


def donation_success(request, pk):
    try:
        donation = get_object_or_404(Donation, pk=pk)
    except ValidationError:
        raise Http404('Donation not found.')
    return render(request, 'donations/success.html', {'donation': donation})

