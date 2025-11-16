"""
Test the enhanced profile scanner
"""
import asyncio
from app.services.profile_scanner import (
    scan_github_profile,
    scan_linkedin_profile,
    scan_portfolio_site,
)


async def test_github_scan():
    """Test GitHub profile scanning"""
    print("\n" + "="*60)
    print("Testing GitHub Profile Scanner")
    print("="*60)
    
    # Test with a popular open-source contributor
    result = await scan_github_profile("torvalds")  # Linus Torvalds
    
    if result["success"]:
        print(f"\nProfile: {result['name']}")
        print(f"Bio: {result['bio']}")
        print(f"Public Repos: {result['public_repos']}")
        print(f"Followers: {result['followers']}")
        
        print("\nTop Programming Languages:")
        for lang in result["languages"][:5]:
            print(f"  - {lang['name']}: {lang['percentage']}%")
        
        print("\nTop Projects:")
        for proj in result["top_projects"][:3]:
            print(f"  - {proj['name']} ({proj['language']})")
            print(f"    Stars: {proj['stars']}, Forks: {proj['forks']}")
            print(f"    {proj['description'][:100]}...")
        
        print("\nTechnologies Found:")
        print(f"  {', '.join(result['technologies'][:10])}")
    else:
        print(f"Error: {result.get('error')}")


async def test_linkedin_scan():
    """Test LinkedIn profile scanning"""
    print("\n" + "="*60)
    print("Testing LinkedIn Profile Scanner")
    print("="*60)
    
    result = await scan_linkedin_profile("https://linkedin.com/in/example-user")
    
    print(f"\nPlatform: {result['platform']}")
    print(f"Message: {result.get('message', '')}")
    print("\nRecommendations:")
    for rec in result.get("recommendations", []):
        print(f"  - {rec}")


async def test_portfolio_scan():
    """Test portfolio site scanning"""
    print("\n" + "="*60)
    print("Testing Portfolio Site Scanner")
    print("="*60)
    
    # Test with a tech blog/portfolio
    result = await scan_portfolio_site("https://example.com")
    
    if result["success"]:
        print(f"\nURL: {result['url']}")
        print(f"\nSections Found:")
        for section, found in result["sections_found"].items():
            print(f"  - {section.title()}: {'✓' if found else '✗'}")
        
        if result["technologies"]:
            print(f"\nTechnologies Detected:")
            print(f"  {', '.join(result['technologies'][:15])}")
        
        print("\nRecommendations:")
        for rec in result["recommendations"][:5]:
            print(f"  - {rec}")
    else:
        print(f"Error: {result.get('error')}")


async def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("ENHANCED PROFILE SCANNER TEST")
    print("="*60)
    
    await test_github_scan()
    await test_linkedin_scan()
    await test_portfolio_scan()
    
    print("\n" + "="*60)
    print("All tests completed!")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
