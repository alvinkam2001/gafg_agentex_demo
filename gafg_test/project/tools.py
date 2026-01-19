"""
Global Atlantic Financial Group - Product Database and Tools

Mock product database with realistic annuity and insurance product information.
Provides tools for product lookup, comparison, eligibility checks, and calculations.
"""
from typing import Dict, List, Optional, Any

# ============================================================================
# Mock Product Database
# ============================================================================

PRODUCTS = {
    "ForeAccumulation II": {
        "product_id": "FA2",
        "type": "Fixed Index Annuity",
        "category": "Accumulation",
        "min_age": 0,
        "max_age": 85,
        "min_premium": 10000,
        "max_premium": 1000000,
        "surrender_period_years": 7,
        "features": [
            "Principal protection from market downside",
            "Market-linked growth potential",
            "Multiple crediting strategies",
            "Death benefit for beneficiaries",
            "Optional income riders"
        ],
        "index_options": ["S&P 500", "Nasdaq-100", "Russell 2000", "Multi-Asset"],
        "crediting_methods": ["Monthly Point-to-Point", "Annual Point-to-Point Cap", "Monthly Average"],
        "typical_cap_rate": "5.5% - 7.5%",
        "participation_rate": "50% - 100%",
        "best_for": ["Long-term growth", "Risk-averse investors", "Retirement accumulation"]
    },
    "ForeIncome II": {
        "product_id": "FI2",
        "type": "Fixed Index Annuity",
        "category": "Income",
        "min_age": 45,
        "max_age": 85,
        "min_premium": 25000,
        "max_premium": 1000000,
        "surrender_period_years": 10,
        "income_start_age": 55,
        "features": [
            "Guaranteed lifetime income",
            "Growth potential before income starts",
            "Flexible withdrawal options",
            "Spousal continuation",
            "Income doubling for nursing home care"
        ],
        "index_options": ["S&P 500", "Balanced Index"],
        "income_rider": {
            "name": "Lifetime Income Benefit Rider",
            "annual_fee": "0.95%",
            "income_rate_age_65": "5.0%",
            "income_rate_age_70": "5.5%",
            "deferral_bonus": "8% simple annual"
        },
        "best_for": ["Retirement income planning", "Longevity protection", "Pension replacement"]
    },
    "Income 150+ SE": {
        "product_id": "I150SE",
        "type": "Fixed Index Annuity",
        "category": "Income",
        "min_age": 50,
        "max_age": 80,
        "min_premium": 50000,
        "max_premium": 2000000,
        "surrender_period_years": 10,
        "income_start_age": 60,
        "features": [
            "150% income bonus at issue",
            "High guaranteed lifetime income",
            "Accelerated income for healthcare needs",
            "Return of premium death benefit",
            "Liquidity with annual free withdrawals"
        ],
        "income_bonus": "150% of premium added to income base immediately",
        "typical_income_rate": "6.0% - 7.5% depending on age",
        "best_for": ["Maximizing retirement income", "High-net-worth retirees", "Late career planners"]
    },
    "ForeCare": {
        "product_id": "FC",
        "type": "Fixed Annuity",
        "category": "Accumulation",
        "min_age": 0,
        "max_age": 85,
        "min_premium": 10000,
        "max_premium": 500000,
        "surrender_period_years": 5,
        "features": [
            "Guaranteed fixed interest rate",
            "Principal protection",
            "Simplified issue process",
            "Predictable growth",
            "Tax-deferred accumulation"
        ],
        "guaranteed_rate_years": 3,
        "typical_rate": "4.5% - 5.5%",
        "best_for": ["Conservative investors", "Short-term goals", "Safety-focused savers"]
    },
    "SecureFore": {
        "product_id": "SF",
        "type": "Fixed Annuity",
        "category": "Accumulation",
        "min_age": 0,
        "max_age": 90,
        "min_premium": 5000,
        "max_premium": 1000000,
        "surrender_period_years": 7,
        "features": [
            "Competitive guaranteed rates",
            "No market risk",
            "Rate lock options",
            "Death benefit protection",
            "Nursing home waiver"
        ],
        "guaranteed_rate_years": 5,
        "typical_rate": "5.0% - 6.0%",
        "best_for": ["Risk-averse savers", "CD alternatives", "Guaranteed returns"]
    },
    "ForeStructured Growth II": {
        "product_id": "FSG2",
        "type": "Registered Index-Linked Annuity (RILA)",
        "category": "Growth",
        "min_age": 0,
        "max_age": 80,
        "min_premium": 10000,
        "max_premium": 1000000,
        "surrender_period_years": 6,
        "features": [
            "Upside market participation",
            "Downside buffer or floor protection",
            "Multiple index options",
            "Flexible crediting strategies",
            "Tax-deferred growth"
        ],
        "buffer_options": ["10% buffer", "15% buffer", "20% buffer"],
        "floor_option": "-10% floor",
        "cap_ranges": "8% - 15% depending on strategy",
        "index_options": ["S&P 500", "Russell 2000", "MSCI EAFE", "Nasdaq-100"],
        "best_for": ["Moderate risk tolerance", "Market participation with protection", "Long-term growth"]
    },
    "ForeCertain": {
        "product_id": "FCT",
        "type": "Immediate Income Annuity",
        "category": "Income",
        "min_age": 50,
        "max_age": 90,
        "min_premium": 25000,
        "max_premium": 5000000,
        "payout_options": [
            "Life Only",
            "Life with 10-year period certain",
            "Life with 20-year period certain",
            "Joint and Survivor",
            "Period Certain Only"
        ],
        "features": [
            "Immediate guaranteed income",
            "Lifetime payment options",
            "Spousal continuation available",
            "Flexible payment frequency",
            "Pension maximization strategy"
        ],
        "payment_frequency": ["Monthly", "Quarterly", "Semi-Annual", "Annual"],
        "best_for": ["Immediate income needs", "Pension replacement", "Longevity insurance"]
    }
}


# ============================================================================
# Tool Functions
# ============================================================================

def get_product_details(product_name: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific Global Atlantic product.

    Args:
        product_name: Name of the product (e.g., "ForeAccumulation II")

    Returns:
        Dictionary with product details or error message
    """
    # Case-insensitive search
    for key, value in PRODUCTS.items():
        if key.lower() == product_name.lower():
            return {
                "success": True,
                "product_name": key,
                "details": value
            }

    # Fuzzy match attempt
    matches = [k for k in PRODUCTS.keys() if product_name.lower() in k.lower()]
    if matches:
        return {
            "success": False,
            "error": f"Product '{product_name}' not found. Did you mean: {', '.join(matches)}?"
        }

    return {
        "success": False,
        "error": f"Product '{product_name}' not found. Available products: {', '.join(PRODUCTS.keys())}"
    }


def list_products_by_type(product_type: Optional[str] = None) -> Dict[str, Any]:
    """
    List all available products, optionally filtered by type.

    Args:
        product_type: Optional filter (e.g., "Fixed Index Annuity", "Income")

    Returns:
        Dictionary with list of products
    """
    if not product_type:
        return {
            "success": True,
            "count": len(PRODUCTS),
            "products": [
                {
                    "name": name,
                    "type": details["type"],
                    "category": details["category"],
                    "product_id": details["product_id"]
                }
                for name, details in PRODUCTS.items()
            ]
        }

    # Filter by type or category
    filtered = []
    search_term = product_type.lower()

    for name, details in PRODUCTS.items():
        if (search_term in details["type"].lower() or
            search_term in details["category"].lower()):
            filtered.append({
                "name": name,
                "type": details["type"],
                "category": details["category"],
                "product_id": details["product_id"]
            })

    return {
        "success": True,
        "filter": product_type,
        "count": len(filtered),
        "products": filtered
    }


def compare_products(product1: str, product2: str) -> Dict[str, Any]:
    """
    Compare two Global Atlantic products side by side.

    Args:
        product1: Name of first product
        product2: Name of second product

    Returns:
        Dictionary with comparison details
    """
    # Get both products
    p1_result = get_product_details(product1)
    p2_result = get_product_details(product2)

    if not p1_result.get("success"):
        return p1_result
    if not p2_result.get("success"):
        return p2_result

    p1_details = p1_result["details"]
    p2_details = p2_result["details"]

    comparison = {
        "success": True,
        "product1": {
            "name": product1,
            "type": p1_details["type"],
            "category": p1_details["category"],
            "min_premium": p1_details["min_premium"],
            "surrender_period_years": p1_details["surrender_period_years"],
            "key_features": p1_details["features"][:3]
        },
        "product2": {
            "name": product2,
            "type": p2_details["type"],
            "category": p2_details["category"],
            "min_premium": p2_details["min_premium"],
            "surrender_period_years": p2_details["surrender_period_years"],
            "key_features": p2_details["features"][:3]
        },
        "differences": []
    }

    # Highlight key differences
    if p1_details["type"] != p2_details["type"]:
        comparison["differences"].append(f"Product type: {p1_details['type']} vs {p2_details['type']}")

    if p1_details["min_premium"] != p2_details["min_premium"]:
        comparison["differences"].append(
            f"Minimum premium: ${p1_details['min_premium']:,} vs ${p2_details['min_premium']:,}"
        )

    if p1_details["surrender_period_years"] != p2_details["surrender_period_years"]:
        comparison["differences"].append(
            f"Surrender period: {p1_details['surrender_period_years']} years vs {p2_details['surrender_period_years']} years"
        )

    return comparison


def check_eligibility(age: int, product_name: str, premium: Optional[int] = None) -> Dict[str, Any]:
    """
    Check if a person is eligible for a specific product based on age and premium.

    Args:
        age: Person's age
        product_name: Name of the product to check
        premium: Optional premium amount to verify

    Returns:
        Dictionary with eligibility status and requirements
    """
    product = get_product_details(product_name)

    if not product.get("success"):
        return product

    details = product["details"]

    # Check age eligibility
    age_eligible = details["min_age"] <= age <= details["max_age"]

    # Check premium if provided
    premium_eligible = True
    premium_msg = ""
    if premium is not None:
        premium_eligible = details["min_premium"] <= premium <= details["max_premium"]
        if not premium_eligible:
            premium_msg = f"Premium must be between ${details['min_premium']:,} and ${details['max_premium']:,}"

    eligible = age_eligible and premium_eligible

    return {
        "success": True,
        "product_name": product_name,
        "eligible": eligible,
        "age": age,
        "age_eligible": age_eligible,
        "age_requirement": f"{details['min_age']}-{details['max_age']} years",
        "premium_eligible": premium_eligible if premium else "Not checked",
        "premium_requirement": f"${details['min_premium']:,} - ${details['max_premium']:,}",
        "premium_message": premium_msg if premium_msg else "Premium within acceptable range" if premium else "No premium specified",
        "reasons": [] if eligible else [
            "Age outside acceptable range" if not age_eligible else None,
            premium_msg if not premium_eligible else None
        ]
    }


def calculate_accumulation(
    principal: float,
    years: int,
    annual_rate: float,
    product_type: str = "fixed"
) -> Dict[str, Any]:
    """
    Calculate projected accumulation for an annuity investment.

    Args:
        principal: Initial premium amount
        years: Number of years to project
        annual_rate: Expected annual return rate (as percentage, e.g., 5.5)
        product_type: "fixed" or "indexed" for different calculation methods

    Returns:
        Dictionary with accumulation projections
    """
    if principal <= 0 or years <= 0 or annual_rate < 0:
        return {
            "success": False,
            "error": "Invalid input: principal and years must be positive, rate must be non-negative"
        }

    rate_decimal = annual_rate / 100

    # Simple compound interest
    final_value = principal * ((1 + rate_decimal) ** years)
    total_gain = final_value - principal

    # Year-by-year breakdown
    yearly_values = []
    for year in range(1, min(years + 1, 11)):  # Show up to 10 years
        value = principal * ((1 + rate_decimal) ** year)
        yearly_values.append({
            "year": year,
            "value": round(value, 2),
            "gain": round(value - principal, 2)
        })

    return {
        "success": True,
        "principal": principal,
        "years": years,
        "annual_rate": annual_rate,
        "product_type": product_type,
        "final_value": round(final_value, 2),
        "total_gain": round(total_gain, 2),
        "total_return_pct": round((total_gain / principal) * 100, 2),
        "yearly_breakdown": yearly_values,
        "note": "This is an illustration only. Actual returns will vary based on market performance and product specifics."
    }


# ============================================================================
# Tool Definitions for LLM
# ============================================================================

GET_PRODUCT_DETAILS_TOOL_DEF = {
    "type": "function",
    "function": {
        "name": "get_product_details",
        "description": "Get detailed information about a specific Global Atlantic annuity or insurance product including features, rates, age limits, and premiums",
        "parameters": {
            "type": "object",
            "properties": {
                "product_name": {
                    "type": "string",
                    "description": "The name of the product (e.g., 'ForeAccumulation II', 'ForeIncome II', 'Income 150+ SE')"
                }
            },
            "required": ["product_name"]
        }
    }
}

LIST_PRODUCTS_TOOL_DEF = {
    "type": "function",
    "function": {
        "name": "list_products_by_type",
        "description": "List all available Global Atlantic products, optionally filtered by type (e.g., 'Fixed Index Annuity', 'Income', 'Accumulation')",
        "parameters": {
            "type": "object",
            "properties": {
                "product_type": {
                    "type": "string",
                    "description": "Optional filter for product type or category (e.g., 'Income', 'Fixed Index Annuity', 'RILA')"
                }
            },
            "required": []
        }
    }
}

COMPARE_PRODUCTS_TOOL_DEF = {
    "type": "function",
    "function": {
        "name": "compare_products",
        "description": "Compare two Global Atlantic products side by side to highlight differences in features, premiums, and terms",
        "parameters": {
            "type": "object",
            "properties": {
                "product1": {
                    "type": "string",
                    "description": "Name of the first product to compare"
                },
                "product2": {
                    "type": "string",
                    "description": "Name of the second product to compare"
                }
            },
            "required": ["product1", "product2"]
        }
    }
}

CHECK_ELIGIBILITY_TOOL_DEF = {
    "type": "function",
    "function": {
        "name": "check_eligibility",
        "description": "Check if a person is eligible for a specific Global Atlantic product based on age and optional premium amount",
        "parameters": {
            "type": "object",
            "properties": {
                "age": {
                    "type": "integer",
                    "description": "The person's age in years"
                },
                "product_name": {
                    "type": "string",
                    "description": "The name of the product to check eligibility for"
                },
                "premium": {
                    "type": "integer",
                    "description": "Optional premium amount in dollars to verify against product minimums/maximums"
                }
            },
            "required": ["age", "product_name"]
        }
    }
}

CALCULATE_ACCUMULATION_TOOL_DEF = {
    "type": "function",
    "function": {
        "name": "calculate_accumulation",
        "description": "Calculate projected accumulation value for an annuity investment over time with compound interest",
        "parameters": {
            "type": "object",
            "properties": {
                "principal": {
                    "type": "number",
                    "description": "Initial premium/investment amount in dollars"
                },
                "years": {
                    "type": "integer",
                    "description": "Number of years to project growth"
                },
                "annual_rate": {
                    "type": "number",
                    "description": "Expected annual return rate as a percentage (e.g., 5.5 for 5.5%)"
                },
                "product_type": {
                    "type": "string",
                    "description": "Type of product: 'fixed' or 'indexed'",
                    "enum": ["fixed", "indexed"]
                }
            },
            "required": ["principal", "years", "annual_rate"]
        }
    }
}
