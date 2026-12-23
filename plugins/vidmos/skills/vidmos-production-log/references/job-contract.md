# Actual provider job · optional companion record

Do not invent jobs during prompt preparation. The static desk schemaVersion1 does not execute jobs. Keep this companion record with the project when actual tools expose one.

Fields: jobId(local stable ID), projectId, shotId, promptId, provider, model, mode, parameters(object), inputAssets[{referenceId,actualFileId,sha256|null}], authorization{budgetLimit|null,currency|null,scope}, state(draft/prepared/authorized/submitted/queued/running/succeeded/failed/cancelled/unknown), providerRequestId|null, returnedOperationUrl|null, submittedAt|null, updatedAt, outputs[{actualFileId,sha256|null}], spend{currency|null,estimated|null,reserved|null,actual|null}, error|null.

null means UNKNOWN. An estimate is not an actual bill. Reconcile uncertain submission using the existing request before retry. Record provider IDs/URLs exactly; this file does not authorize accessing them. Only actual output and review can produce a take decision. Preserve failed jobs and prompt revisions. Keys and tokens are never project fields.
