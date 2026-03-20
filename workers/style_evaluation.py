"""
Called at the end of each quarter to evaluate artwork and update the style keeper.
Run via: python -m workers.style_evaluation --quarter Q --year YYYY
"""
import argparse
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lib.style_keeper import StyleKeeper
from lib.supabase_integration import SupabaseIntegration

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--quarter', type=int, required=True)
    parser.add_argument('--year', type=int, required=True)
    parser.add_argument('--notes', type=str, default=None)
    args = parser.parse_args()

    supabase = SupabaseIntegration()
    style_keeper = StyleKeeper()

    # Get all sermon art URLs for this quarter from Supabase
    start_month = (args.quarter - 1) * 3 + 1
    end_month = args.quarter * 3 + 1
    start_date = f"{args.year}-{start_month:02d}-01"
    end_date = f"{args.year}-{end_month:02d}-01" if end_month <= 12 else f"{args.year+1}-01-01"

    result = supabase.client.table('sermons').select('art_source_url').eq('status', 'approved').not_.is_('art_source_url', None).gte('upload_date', start_date).lt('upload_date', end_date).execute()
    church_art_urls = [r['art_source_url'] for r in result.data if r.get('art_source_url')]

    print(f"Found {len(church_art_urls)} artwork URLs for Q{args.quarter} {args.year}")

    new_prompt = style_keeper.evaluate_and_update(
        args.quarter, args.year, church_art_urls, args.notes
    )
    print(f"Style keeper updated for Q{args.quarter} {args.year}:")
    print(new_prompt)

if __name__ == '__main__':
    main()