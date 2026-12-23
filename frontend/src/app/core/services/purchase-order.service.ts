import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import {
  PurchaseOrder,
  PurchaseOrderDetail,
  ApprovalHistory,
  ApprovalDecisionRequest,
  ApprovalDecisionResponse,
} from '../models/purchase-order.models';

@Injectable({
  providedIn: 'root',
})
export class PurchaseOrderService {
  private readonly http = inject(HttpClient);

  private readonly baseUrl = '/api/purchase-orders';

  listOrders(): Observable<PurchaseOrder[]> {
    return this.http.get<PurchaseOrder[]>(this.baseUrl);
  }

  getOrder(orderId: number): Observable<PurchaseOrderDetail> {
    return this.http.get<PurchaseOrderDetail>(
      `${this.baseUrl}/${orderId}`,
    );
  }

  getApprovalHistory(orderId: number): Observable<ApprovalHistory> {
    return this.http.get<ApprovalHistory>(
      `${this.baseUrl}/${orderId}/approvals`,
    );
  }

  submitDecision(
    orderId: number,
    request: ApprovalDecisionRequest,
  ): Observable<ApprovalDecisionResponse> {
    return this.http.post<ApprovalDecisionResponse>(
      `${this.baseUrl}/${orderId}/approvals`,
      request,
    );
  }
}