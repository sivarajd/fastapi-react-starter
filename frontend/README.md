# MyApp Frontend

This is the frontend component of the MyApp healthcare scheduling solution. It's built with React and provides a user-friendly interface for admin, managers, employees and customers.

## Features

- **React 18+**: Modern React with hooks and functional components
- **TypeScript**: Type-safe JavaScript
- **Vite**: Fast build tool and development server
- **TanStack Router**: Type-safe routing
- **Redux**: State management with Redux Toolkit
- **Tailwind CSS**: Utility-first CSS framework
- **WCAG 2.1 AA**: Accessibility compliance
- **Jest & React Testing Library**: Unit and component testing
- **Playwright**: End-to-end testing

## Project Structure

```
frontend/
├── public/                 # Public assets
├── src/                    # Source code
│   ├── main.tsx            # Entry point
│   ├── App.tsx             # Root component
│   ├── theme.tsx           # Theme configuration
│   ├── utils.ts            # Utility functions
│   ├── vite-env.d.ts       # Vite environment types
│   ├── store/              # Redux store
│   ├── client/             # API client
│   ├── components/         # React components
│   ├── hooks/              # Custom hooks
│   ├── routes/             # Application routes
│   ├── contexts/           # React contexts
│   ├── services/           # Service modules
│   └── utils/              # Utility modules
├── tests/                  # Test suite
├── .dockerignore           # Docker ignore file
├── .env                    # Environment variables
├── .gitignore              # Git ignore file
├── .nvmrc                  # Node version
├── .eslintrc.js            # ESLint configuration
├── .prettierrc             # Prettier configuration
├── biome.json              # Biome configuration
├── Dockerfile              # Docker configuration
├── index.html              # HTML entry point
├── nginx.conf              # Nginx configuration
├── openapi-ts.config.ts    # OpenAPI TypeScript configuration
├── package.json            # NPM package configuration
├── package-lock.json       # NPM lock file
├── playwright.config.ts    # Playwright configuration
├── tsconfig.json           # TypeScript configuration
├── tsconfig.node.json      # Node TypeScript configuration
├── vite.config.ts          # Vite configuration
└── README.md               # Frontend documentation
```

## Development Setup

### Prerequisites

- Node.js 18+
- npm 8+

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Set up environment variables:
   ```bash
   cp .env.example .env
   ```

3. Update the environment variables in the `.env` file with your configuration.

4. Run the development server:
   ```bash
   npm run dev
   ```

5. Access the application:
   - http://localhost:3000

## Available Scripts

- `npm run dev`: Start the development server
- `npm run build`: Build the production bundle
- `npm run preview`: Preview the production build
- `npm run lint`: Lint the code
- `npm run format`: Format the code
- `npm test`: Run tests
- `npm run test:e2e`: Run end-to-end tests
- `npm run generate-client`: Generate API client from OpenAPI specification

## Testing

Run unit and component tests:

```bash
npm test
```

Run end-to-end tests:

```bash
npm run test:e2e
```

## Building for Production

Build the production bundle:

```bash
npm run build
```

Preview the production build:

```bash
npm run preview
```
