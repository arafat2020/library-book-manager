export interface BookFields {
  title: string;
  author: string;
  category: string;
  published_year: number;
}

export interface Book extends BookFields {
  id: number;
  is_borrowed: boolean;
  borrower_name: string | null;
  created_at: string;
}

export interface BookFilters {
  search: string;
  category: string;
}
