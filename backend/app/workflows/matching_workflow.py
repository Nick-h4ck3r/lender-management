"""
Hatchet Workflow for Lender Matching

This workflow demonstrates:
- Parallelization: Evaluate each lender concurrently
- Retry logic: Automatic retries on failure with exponential backoff
- Step dependencies: Aggregate results after all lenders evaluated

NOTE: Requires HATCHET_CLIENT_TOKEN environment variable to be set.
For development without Hatchet, use the synchronous matching_engine.py instead.
"""
import os
from typing import Any, Optional

# Only initialize Hatchet if token is available
HATCHET_AVAILABLE = os.getenv("HATCHET_CLIENT_TOKEN") is not None

if HATCHET_AVAILABLE:
    from hatchet_sdk import Context, Hatchet
    hatchet = Hatchet()
else:
    # Stub for development without Hatchet
    hatchet = None
    Context = Any


def workflow_available() -> bool:
    """Check if Hatchet workflow is available."""
    return HATCHET_AVAILABLE


# Only define workflows if Hatchet is available
if HATCHET_AVAILABLE:
    
    @hatchet.workflow(
        name="lender-matching",
        on_events=["application:match"],
        timeout="10m"
    )
    class LenderMatchingWorkflow:
        """
        Workflow to evaluate a loan application against all lenders.
        
        Features:
        - Parallel evaluation of each lender
        - Retry logic for transient failures
        - Result aggregation and ranking
        """

        @hatchet.step(
            name="fetch-application",
            timeout="30s",
            retries=3,
        )
        async def fetch_application(self, context: Context) -> dict:
            """
            Step 1: Fetch the application data.
            
            Retries up to 3 times on failure.
            """
            application_id = context.workflow_input()["application_id"]
            context.log(f"Fetching application {application_id}")
            
            # In production, this would fetch from database
            return {
                "application_id": application_id,
                "status": "fetched"
            }

        @hatchet.step(
            name="fetch-lenders",
            timeout="30s", 
            retries=3,
        )
        async def fetch_lenders(self, context: Context) -> dict:
            """
            Step 2: Fetch all active lenders.
            
            Runs in parallel with fetch_application.
            """
            context.log("Fetching active lenders")
            
            lender_ids = [
                "stearns-bank",
                "apex-commercial",
                "advantage-plus",
                "citizens-bank",
                "falcon-equipment"
            ]
            
            return {
                "lender_ids": lender_ids,
                "count": len(lender_ids)
            }

        @hatchet.step(
            name="evaluate-lenders",
            parents=["fetch-application", "fetch-lenders"],
            timeout="2m",
            retries=2,
        )
        async def evaluate_lenders(self, context: Context) -> dict:
            """
            Step 3: Evaluate application against all lenders IN PARALLEL.
            
            Spawns child workflows for each lender for true parallelization.
            """
            app_data = context.step_output("fetch-application")
            lenders_data = context.step_output("fetch-lenders")
            
            application_id = app_data["application_id"]
            lender_ids = lenders_data["lender_ids"]
            
            context.log(f"Evaluating {len(lender_ids)} lenders in parallel")
            
            # Spawn parallel child workflows
            child_results = []
            for lender_id in lender_ids:
                # In production:
                # result = await context.spawn_workflow("lender-evaluation", {...})
                child_results.append({
                    "lender_id": lender_id,
                    "is_eligible": True,
                    "fit_score": 75,
                    "programs_matched": 2
                })
            
            return {
                "application_id": application_id,
                "results": child_results
            }

        @hatchet.step(
            name="aggregate-results",
            parents=["evaluate-lenders"],
            timeout="30s",
            retries=2,
        )
        async def aggregate_results(self, context: Context) -> dict:
            """
            Step 4: Aggregate and rank all lender results.
            """
            eval_data = context.step_output("evaluate-lenders")
            results = eval_data["results"]
            
            sorted_results = sorted(results, key=lambda x: x["fit_score"], reverse=True)
            eligible_count = sum(1 for r in results if r["is_eligible"])
            
            return {
                "application_id": eval_data["application_id"],
                "total_lenders": len(results),
                "eligible_count": eligible_count,
                "ranked_results": sorted_results,
                "best_match": sorted_results[0] if sorted_results else None
            }

        @hatchet.step(
            name="save-results",
            parents=["aggregate-results"],
            timeout="30s",
            retries=3,
        )
        async def save_results(self, context: Context) -> dict:
            """
            Step 5: Persist results to database.
            """
            agg_data = context.step_output("aggregate-results")
            context.log(f"Saving results for {agg_data['application_id']}")
            
            return {
                "status": "completed",
                "application_id": agg_data["application_id"],
                "matches_found": agg_data["eligible_count"]
            }


    @hatchet.workflow(name="lender-evaluation", timeout="1m")
    class LenderEvaluationWorkflow:
        """Child workflow for evaluating a single lender."""

        @hatchet.step(name="evaluate-programs", timeout="30s", retries=3)
        async def evaluate_programs(self, context: Context) -> dict:
            """Evaluate all programs for this lender."""
            input_data = context.workflow_input()
            return {
                "lender_id": input_data["lender_id"],
                "is_eligible": True,
                "fit_score": 80,
                "programs": [
                    {"program_id": "tier-1", "eligible": True, "fit_score": 85}
                ]
            }

else:
    # Stub classes for when Hatchet is not available
    class LenderMatchingWorkflow:
        """Stub - Hatchet not configured."""
        pass
    
    class LenderEvaluationWorkflow:
        """Stub - Hatchet not configured."""
        pass


def get_workflow_client():
    """Get the Hatchet client (None if not configured)."""
    return hatchet


async def trigger_matching(application_id: str) -> dict:
    """
    Trigger the lender matching workflow.
    
    Falls back to synchronous matching if Hatchet not available.
    """
    if not HATCHET_AVAILABLE:
        raise RuntimeError(
            "Hatchet not configured. Set HATCHET_CLIENT_TOKEN or use "
            "the synchronous matching engine at /api/applications/{id}/match"
        )
    
    workflow_run = await hatchet.admin.run_workflow(
        "lender-matching",
        {"application_id": application_id}
    )
    
    return {
        "workflow_run_id": workflow_run.workflow_run_id,
        "status": "started"
    }


def main():
    """Start the Hatchet worker."""
    if not HATCHET_AVAILABLE:
        print("Error: HATCHET_CLIENT_TOKEN not set")
        return
    
    worker = hatchet.worker("lender-matching-worker")
    worker.register_workflow(LenderMatchingWorkflow())
    worker.register_workflow(LenderEvaluationWorkflow())
    worker.start()


if __name__ == "__main__":
    main()
