import requests
from bs4 import BeautifulSoup
import json
import argparse
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import time
import os
import re

class ECourtsScraper:
    def __init__(self):
        self.base_url = "https://services.ecourts.gov.in/ecourtindia_v6"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        self.initialize_session()
        
    def initialize_session(self):
        """Initialize session by visiting the main page"""
        try:
            response = self.session.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                print("Session initialized successfully")
            time.sleep(1)  # Polite delay
        except Exception as e:
            print(f"Warning: Could not initialize session: {e}")
    
    def search_by_cnr(self, cnr: str) -> Optional[Dict]:
        """Search case by CNR number"""
        try:
            print(f"Searching for CNR: {cnr}")
            
            # Navigate to CNR search page
            search_url = f"{self.base_url}/"
            response = self.session.get(search_url, timeout=10)
            
            # Submit CNR search
            # Note: Actual endpoint may vary - inspect eCourts website
            search_post_url = f"{self.base_url}/casedetails.do"
            
            payload = {
                'cnr_number': cnr.strip(),
                'search_type': 'cnr'
            }
            
            response = self.session.post(search_post_url, data=payload, timeout=15)
            
            if response.status_code == 200:
                return self._parse_case_details(response.text, cnr)
            else:
                print(f"Error: Received status code {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Network error: {e}")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def search_by_case_details(self, case_type: str, case_number: str, 
                               case_year: str) -> Optional[Dict]:
        """Search case by case type, number, and year"""
        try:
            case_id = f"{case_type}/{case_number}/{case_year}"
            print(f"Searching for case: {case_id}")
            
            search_post_url = f"{self.base_url}/casedetails.do"
            
            payload = {
                'case_type': case_type.strip().upper(),
                'case_no': case_number.strip(),
                'case_year': case_year.strip(),
                'search_type': 'case_number'
            }
            
            response = self.session.post(search_post_url, data=payload, timeout=15)
            
            if response.status_code == 200:
                return self._parse_case_details(response.text, case_id)
            else:
                print(f"Error: Received status code {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def _parse_case_details(self, html_content: str, case_id: str) -> Dict:
        """Parse case details from HTML response"""
        try:
            soup = BeautifulSoup(html_content, 'lxml')
            
            case_data = {
                'case_id': case_id,
                'timestamp': datetime.now().isoformat(),
                'found': False,
                'case_number': None,
                'case_type': None,
                'filing_date': None,
                'registration_date': None,
                'status': None,
                'petitioner': None,
                'respondent': None,
                'court_name': None,
                'judge': None,
                'listings': []
            }
            
            # Look for case details table
            # Note: CSS selectors may need adjustment based on actual HTML structure
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    
                    if len(cells) >= 2:
                        label = cells[0].get_text(strip=True).lower()
                        value = cells[1].get_text(strip=True)
                        
                        # Extract case information
                        if 'case number' in label or 'case no' in label:
                            case_data['case_number'] = value
                            case_data['found'] = True
                        elif 'case type' in label:
                            case_data['case_type'] = value
                        elif 'filing date' in label:
                            case_data['filing_date'] = value
                        elif 'registration' in label and 'date' in label:
                            case_data['registration_date'] = value
                        elif 'status' in label:
                            case_data['status'] = value
                        elif 'petitioner' in label or 'plaintiff' in label:
                            case_data['petitioner'] = value
                        elif 'respondent' in label or 'defendant' in label:
                            case_data['respondent'] = value
                        elif 'court' in label and 'name' in label:
                            case_data['court_name'] = value
                        elif 'judge' in label:
                            case_data['judge'] = value
            
            # Look for listing information
            listing_section = soup.find('div', {'id': re.compile(r'listing|hearings?', re.I)})
            if listing_section:
                case_data['listings'] = self._parse_listings(listing_section)
            
            if not case_data['found']:
                # Check if there's an error message
                error_div = soup.find('div', class_=re.compile(r'error|alert', re.I))
                if error_div:
                    print(f"Error from website: {error_div.get_text(strip=True)}")
            
            return case_data
            
        except Exception as e:
            print(f"Error parsing case details: {e}")
            return {
                'case_id': case_id,
                'timestamp': datetime.now().isoformat(),
                'found': False,
                'error': str(e)
            }
    
    def _parse_listings(self, listing_html) -> List[Dict]:
        """Parse listing/hearing information"""
        listings = []
        
        try:
            # Find table with listing information
            table = listing_html.find('table')
            if table:
                rows = table.find_all('tr')[1:]  # Skip header
                
                for row in rows:
                    cells = row.find_all('td')
                    if len(cells) >= 3:
                        listing = {
                            'date': cells[0].get_text(strip=True),
                            'serial_number': cells[1].get_text(strip=True) if len(cells) > 1 else None,
                            'court': cells[2].get_text(strip=True) if len(cells) > 2 else None,
                            'purpose': cells[3].get_text(strip=True) if len(cells) > 3 else None
                        }
                        listings.append(listing)
        except Exception as e:
            print(f"Error parsing listings: {e}")
        
        return listings
    
    def check_listing(self, case_id: str, check_date: str = "today", 
                     case_data: Optional[Dict] = None) -> Dict:
        """Check if case is listed today or tomorrow"""
        today = datetime.now().date()
        tomorrow = today + timedelta(days=1)
        
        target_date = today if check_date == "today" else tomorrow
        target_date_str = target_date.strftime('%d-%m-%Y')
        
        result = {
            'case_id': case_id,
            'check_date': check_date,
            'target_date': target_date_str,
            'is_listed': False,
            'serial_number': None,
            'court_name': None,
            'purpose': None,
            'listing_details': None
        }
        
        print(f"Checking listing for {case_id} on {target_date_str}...")
        
        # If case_data is provided and has listings, check them
        if case_data and 'listings' in case_data and case_data['listings']:
            for listing in case_data['listings']:
                listing_date = listing.get('date', '')
                
                # Try to match the date
                if target_date_str in listing_date or self._normalize_date(listing_date) == target_date_str:
                    result['is_listed'] = True
                    result['serial_number'] = listing.get('serial_number')
                    result['court_name'] = listing.get('court')
                    result['purpose'] = listing.get('purpose')
                    result['listing_details'] = listing
                    break
        
        return result
    
    def _normalize_date(self, date_str: str) -> str:
        """Normalize date string to DD-MM-YYYY format"""
        try:
            # Try different date formats
            for fmt in ['%d-%m-%Y', '%d/%m/%Y', '%Y-%m-%d', '%d.%m.%Y']:
                try:
                    dt = datetime.strptime(date_str.strip(), fmt)
                    return dt.strftime('%d-%m-%Y')
                except ValueError:
                    continue
            return date_str
        except:
            return date_str
    
    def download_case_pdf(self, case_id: str, output_dir: str = "downloads") -> Optional[str]:
        """Download case PDF if available"""
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            print(f"Attempting to download PDF for case: {case_id}")
            
            # Try common PDF endpoints
            pdf_endpoints = [
                f"{self.base_url}/case_pdf.do",
                f"{self.base_url}/downloadPDF.do",
                f"{self.base_url}/getCasePDF.do"
            ]
            
            for endpoint in pdf_endpoints:
                try:
                    params = {'case_id': case_id}
                    response = self.session.get(endpoint, params=params, timeout=15)
                    
                    content_type = response.headers.get('Content-Type', '').lower()
                    
                    if response.status_code == 200 and 'pdf' in content_type:
                        filename = f"{output_dir}/{case_id.replace('/', '_').replace('\\', '_')}.pdf"
                        with open(filename, 'wb') as f:
                            f.write(response.content)
                        print(f"✓ PDF downloaded: {filename}")
                        return filename
                except:
                    continue
            
            print("✗ PDF not available for this case")
            return None
                
        except Exception as e:
            print(f"Error downloading PDF: {e}")
            return None
    
    def download_cause_list(self, date: str = "today", state_code: str = None, 
                           dist_code: str = None, court_code: str = None) -> Optional[Dict]:
        """Download entire cause list for specified date"""
        try:
            if date == "today":
                target_date = datetime.now()
            elif date == "tomorrow":
                target_date = datetime.now() + timedelta(days=1)
            else:
                try:
                    target_date = datetime.strptime(date, '%Y-%m-%d')
                except:
                    target_date = datetime.strptime(date, '%d-%m-%Y')
            
            date_str = target_date.strftime('%d-%m-%Y')
            
            print(f"Fetching cause list for {date_str}...")
            
            # Cause list URL (may need adjustment)
            url = f"{self.base_url}/causelist.do"
            
            payload = {
                'date': date_str,
            }
            
            if state_code:
                payload['state_code'] = state_code
            if dist_code:
                payload['dist_code'] = dist_code
            if court_code:
                payload['court_code'] = court_code
            
            response = self.session.post(url, data=payload, timeout=20)
            
            if response.status_code == 200:
                cause_list = self._parse_cause_list(response.text, date_str)
                print(f"✓ Retrieved {cause_list.get('total_cases', 0)} cases")
                return cause_list
            else:
                print(f"✗ Error fetching cause list: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def _parse_cause_list(self, html_content: str, date: str) -> Dict:
        """Parse cause list from HTML response"""
        try:
            soup = BeautifulSoup(html_content, 'lxml')
            
            cause_list = {
                'date': date,
                'retrieved_at': datetime.now().isoformat(),
                'total_cases': 0,
                'courts': {},
                'cases': []
            }
            
            # Find all tables containing case information
            tables = soup.find_all('table')
            
            for table in tables:
                # Look for court name header
                court_header = table.find_previous(['h2', 'h3', 'h4'])
                court_name = court_header.get_text(strip=True) if court_header else "Unknown Court"
                
                if court_name not in cause_list['courts']:
                    cause_list['courts'][court_name] = []
                
                rows = table.find_all('tr')
                
                # Skip header row
                for row in rows[1:]:
                    cells = row.find_all('td')
                    
                    if len(cells) >= 3:
                        case_info = {
                            'serial_number': cells[0].get_text(strip=True),
                            'case_number': cells[1].get_text(strip=True) if len(cells) > 1 else None,
                            'parties': cells[2].get_text(strip=True) if len(cells) > 2 else None,
                            'purpose': cells[3].get_text(strip=True) if len(cells) > 3 else None,
                            'court': court_name
                        }
                        
                        cause_list['cases'].append(case_info)
                        cause_list['courts'][court_name].append(case_info)
                        cause_list['total_cases'] += 1
            
            return cause_list
            
        except Exception as e:
            print(f"Error parsing cause list: {e}")
            return {
                'date': date,
                'retrieved_at': datetime.now().isoformat(),
                'total_cases': 0,
                'cases': [],
                'error': str(e)
            }
    
    def save_to_file(self, data: Dict, filename: str, format: str = "json"):
        """Save results to file"""
        try:
            os.makedirs("output", exist_ok=True)
            filepath = f"output/{filename}"
            
            if format == "json":
                filepath += ".json"
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                filepath += ".txt"
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(self._format_as_text(data))
            
            print(f"✓ Results saved to: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"✗ Error saving file: {e}")
            return None
    
    def _format_as_text(self, data: Dict) -> str:
        """Format data as readable text"""
        lines = []
        lines.append("="*60)
        lines.append("ECOURTS CASE INFORMATION")
        lines.append("="*60)
        lines.append("")
        
        for key, value in data.items():
            if isinstance(value, (dict, list)):
                lines.append(f"{key.upper()}:")
                lines.append(json.dumps(value, indent=2))
            else:
                lines.append(f"{key.replace('_', ' ').title()}: {value}")
        
        lines.append("")
        lines.append("="*60)
        return "\n".join(lines)


def print_banner():
    """Print application banner"""
    banner = """
╔════════════════════════════════════════════════════════════╗
║           eCourts India - Case Listing Scraper            ║
║                  Intern Task Submission                    ║
╚════════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():
    print_banner()
    
    parser = argparse.ArgumentParser(
        description='eCourts Case Listing Scraper - Fetch court listings and case details',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Search by CNR:
    %(prog)s --cnr "DLNW01-123456-2023"
  
  Search by case details:
    %(prog)s --case-type "CS" --case-number "123" --case-year "2023"
  
  Check if listed today:
    %(prog)s --cnr "DLNW01-123456-2023" --today
  
  Check if listed tomorrow:
    %(prog)s --case-type "CS" --case-number "123" --case-year "2023" --tomorrow
  
  Download case PDF:
    %(prog)s --cnr "DLNW01-123456-2023" --download-pdf
  
  Download today's cause list:
    %(prog)s --causelist --today
  
  Download tomorrow's cause list:
    %(prog)s --causelist --tomorrow
  
  Full example:
    %(prog)s --cnr "DLNW01-123456-2023" --today --download-pdf --output-format json
        """
    )
    
    # Search options
    search_group = parser.add_argument_group('Search Options')
    search_group.add_argument('--cnr', help='CNR number of the case')
    search_group.add_argument('--case-type', help='Case type (e.g., CS, CR, CRL)')
    search_group.add_argument('--case-number', help='Case number')
    search_group.add_argument('--case-year', help='Case year (e.g., 2023)')
    
    # Listing check options
    listing_group = parser.add_argument_group('Listing Check Options')
    listing_group.add_argument('--today', action='store_true', 
                              help='Check if case is listed today')
    listing_group.add_argument('--tomorrow', action='store_true', 
                              help='Check if case is listed tomorrow')
    
    # Additional options
    action_group = parser.add_argument_group('Additional Actions')
    action_group.add_argument('--download-pdf', action='store_true', 
                            help='Download case PDF if available')
    action_group.add_argument('--causelist', action='store_true', 
                            help='Download entire cause list')
    
    # Location codes
    location_group = parser.add_argument_group('Location Codes (Optional)')
    location_group.add_argument('--state-code', help='State code')
    location_group.add_argument('--dist-code', help='District code')
    location_group.add_argument('--court-code', help='Court code')
    
    # Output options
    output_group = parser.add_argument_group('Output Options')
    output_group.add_argument('--output-format', choices=['json', 'txt'], 
                            default='json', help='Output format (default: json)')
    
    args = parser.parse_args()
    
    # Initialize scraper
    scraper = ECourtsScraper()
    
    # Handle cause list download
    if args.causelist:
        date = "today" if args.today else "tomorrow" if args.tomorrow else "today"
        cause_list = scraper.download_cause_list(
            date=date,
            state_code=args.state_code,
            dist_code=args.dist_code,
            court_code=args.court_code
        )
        
        if cause_list:
            print("\n" + "="*60)
            print(f"CAUSE LIST - {date.upper()} ({cause_list['date']})")
            print("="*60)
            print(f"Total Cases: {cause_list['total_cases']}")
            print(f"Courts: {len(cause_list['courts'])}")
            
            if cause_list['total_cases'] > 0 and cause_list['total_cases'] <= 20:
                print("\nCase Listings:")
                for i, case in enumerate(cause_list['cases'][:20], 1):
                    print(f"\n{i}. SR#{case['serial_number']} - {case['case_number']}")
                    print(f"   Court: {case['court']}")
                    print(f"   Parties: {case['parties']}")
            elif cause_list['total_cases'] > 20:
                print(f"\n(Showing summary - full details saved to file)")
            
            filename = f"causelist_{date}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            scraper.save_to_file(cause_list, filename, args.output_format)
        
        return
    
    # Handle case search
    case_data = None
    case_id = None
    
    if args.cnr:
        case_data = scraper.search_by_cnr(args.cnr)
        case_id = args.cnr
        
    elif args.case_type and args.case_number and args.case_year:
        case_data = scraper.search_by_case_details(
            args.case_type, args.case_number, args.case_year
        )
        case_id = f"{args.case_type}/{args.case_number}/{args.case_year}"
    else:
        parser.print_help()
        return
    
    if not case_data or not case_data.get('found'):
        print("\n" + "="*60)
        print("✗ Case not found or error occurred")
        print("="*60)
        return
    
    # Display case details
    print("\n" + "="*60)
    print("CASE DETAILS")
    print("="*60)
    print(f"Case ID: {case_data.get('case_id')}")
    if case_data.get('case_number'):
        print(f"Case Number: {case_data.get('case_number')}")
    if case_data.get('case_type'):
        print(f"Case Type: {case_data.get('case_type')}")
    if case_data.get('filing_date'):
        print(f"Filing Date: {case_data.get('filing_date')}")
    if case_data.get('status'):
        print(f"Status: {case_data.get('status')}")
    if case_data.get('petitioner'):
        print(f"Petitioner: {case_data.get('petitioner')}")
    if case_data.get('respondent'):
        print(f"Respondent: {case_data.get('respondent')}")
    if case_data.get('court_name'):
        print(f"Court: {case_data.get('court_name')}")
    if case_data.get('judge'):
        print(f"Judge: {case_data.get('judge')}")
    
    # Check listings
    if args.today or args.tomorrow:
        check_date = "today" if args.today else "tomorrow"
        listing_info = scraper.check_listing(case_id, check_date, case_data)
        
        print("\n" + "="*60)
        print(f"LISTING CHECK - {check_date.upper()} ({listing_info['target_date']})")
        print("="*60)
        
        if listing_info['is_listed']:
            print(f"✓ Case IS LISTED on {listing_info['target_date']}")
            if listing_info['serial_number']:
                print(f"  Serial Number: {listing_info['serial_number']}")
            if listing_info['court_name']:
                print(f"  Court Name: {listing_info['court_name']}")
            if listing_info['purpose']:
                print(f"  Purpose: {listing_info['purpose']}")
        else:
            print(f"✗ Case is NOT listed on {listing_info['target_date']}")
        
        case_data['listing_check'] = listing_info
    
    # Download PDF
    if args.download_pdf:
        print("\n" + "="*60)
        print("PDF DOWNLOAD")
        print("="*60)
        pdf_path = scraper.download_case_pdf(case_id)
        case_data['pdf_path'] = pdf_path
    
    # Save results
    filename = f"case_{case_id.replace('/', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    scraper.save_to_file(case_data, filename, args.output_format)
    
    print("\n" + "="*60)
    print("✓ COMPLETED SUCCESSFULLY")
    print("="*60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()