"""ETL Pipeline — extract, transform, load workflow."""

from jade.core import flow, task


@task(name="extract", retries=2, retry_delay=1.0)
def extract():
    """Simulate data extraction."""
    data = {"rows": [1, 2, 3, 4, 5], "source": "database"}
    print(f"Extracted {len(data['rows'])} rows")
    return data


@task(name="transform", depends_on=["extract"])
def transform(upstream):
    """Transform extracted data."""
    rows = upstream["extract"]["rows"]
    transformed = [x * 10 for x in rows]
    print(f"Transformed {len(transformed)} rows")
    return {"rows": transformed}


@task(name="validate", depends_on=["transform"])
def validate(upstream):
    """Validate transformed data."""
    rows = upstream["transform"]["rows"]
    assert all(x >= 10 for x in rows), "Validation failed: values too small"
    print(f"Validated {len(rows)} rows")
    return {"valid": True, "count": len(rows)}


@task(name="load", depends_on=["validate"])
def load(upstream):
    """Load validated data to destination."""
    count = upstream["validate"]["count"]
    print(f"Loaded {count} rows to destination")
    return {"loaded": count}


@flow(name="etl_pipeline", description="Extract, transform, validate, and load data")
def etl_pipeline():
    return [extract, transform, validate, load]
